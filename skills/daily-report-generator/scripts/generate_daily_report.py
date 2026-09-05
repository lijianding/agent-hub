#!/usr/bin/env python3
"""从归一化的日报 JSON 生成 daily_report.md 和 daily_report.html。

功能特性：
- 汇报人信息显示在日报中（默认：丁立建）
- 不显示数据来源概览信息
- 不显示来源地址和腾讯文档地址
- 输出路径层级：{output.path}/{汇报人}_工作日报/{日期}/  → 文件名：汇报人_日期_日报
- 重点任务：优先级为 A/S 或影响度为高
- 明日计划：根据计划完成日期生成
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import os
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from source_fetcher import fetch_configured_sources, _generate_tomorrow_plan, _text


# =============================================================================
# 状态标签与样式
# =============================================================================
STATUS_LABELS = {
    "completed": "已完成",
    "in_progress": "进行中",
    "pending_followup": "待跟进",
    "blocked": "阻塞",
    "delayed": "延期",
    "not_started": "未开始",
    "unknown": "未知",
}

STATUS_CLASS = {
    "completed": "bg-emerald-100 text-emerald-800",
    "in_progress": "bg-blue-100 text-blue-800",
    "pending_followup": "bg-amber-100 text-amber-800",
    "blocked": "bg-rose-100 text-rose-800",
    "delayed": "bg-rose-100 text-rose-800",
    "not_started": "bg-slate-100 text-slate-700",
    "unknown": "bg-slate-100 text-slate-700",
}

# 默认配置
DEFAULT_REPORTER = "丁立建"
DEFAULT_OUTPUT_DIR = "/Users/mac/WinCode/output"


# =============================================================================
# 工具函数
# =============================================================================

def text(value: Any, default: str = "") -> str:
    """安全字符串转换"""
    if value is None:
        return default
    if isinstance(value, list):
        return "、".join(str(item) for item in value if item)
    return str(value).strip() or default


def esc(value: Any) -> str:
    """HTML 转义"""
    return html_mod.escape(text(value, "-"))


def norm_status(value: Any) -> str:
    """标准化状态值"""
    status = text(value, "unknown").lower()
    return status if status in STATUS_LABELS else "unknown"


# =============================================================================
# 配置加载
# =============================================================================

CONFIG_TEMPLATE: dict[str, Any] = {
    "reporter": {
        "name": "丁立建",
        "department": "",
        "email": "",
    },
    "output": {
        "path": "/Users/mac/WinCode/output",
        "directory": "/Users/mac/WinCode/output",
        "formats": ["md", "html"],
    },
    "tencent_docs": [
        {
            "enabled": False,
            "name": "腾讯文档",
            "url": "",
            "sheet": "",
            "range": "",
            "date_field": "actual_date",
            "page_size": 60,
            "max_rows": 600,
            "local_path": "",
            "project": "",
            "hospital": "",
            "customer": "",
            "note": "填写日报数据所在的腾讯文档地址，可复制多个对象配置多个文档",
        }
    ],
    "kingsoft_docs": [
        {
            "enabled": False,
            "name": "金山文档",
            "url": "",
            "file_id": "",
            "sheet_id": "",
            "sheet": "",
            "range": "",
            "date_field": "actual_date",
            "local_path": "",
            "project": "",
            "hospital": "",
            "customer": "",
            "note": "填写日报数据所在的金山文档地址，可复制多个对象配置多个文档",
        }
    ],
    "ticket_mcp": {
        "enabled": False,
        "name": "事件单 MCP",
        "server": "",
        "tool": "",
        "query": {},
        "note": "填写事件单 MCP 的服务名和工具名",
    },
}


def load_payload(path: Path | None, from_stdin: bool = False) -> dict[str, Any]:
    """加载归一化的日报 JSON

    Args:
        path: JSON 文件路径（None 表示不读文件）
        from_stdin: 是否从标准输入读取
    """
    if from_stdin:
        data = sys.stdin.read()
        if not data.strip():
            raise ValueError("stdin 无数据输入，请通过管道传入日报 JSON")
        payload = json.loads(data)
    elif path is not None:
        with path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
    else:
        return {"meta": {}, "tasks": []}

    if isinstance(payload, list):
        return {"tasks": payload}
    if not isinstance(payload, dict):
        raise ValueError("Input JSON must be an object or a task list.")
    payload.setdefault("tasks", [])
    return payload


def load_config(path: Path | None) -> dict[str, Any]:
    """加载配置文件"""
    if path is None:
        return {}
    with path.open("r", encoding="utf-8") as f:
        config = json.load(f)
    if not isinstance(config, dict):
        raise ValueError("Config JSON must be an object.")
    return config


def write_config_template(path: Path) -> None:
    """写入配置模板"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(CONFIG_TEMPLATE, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# =============================================================================
# 数据合并
# =============================================================================

def merge_source_payload(payload: dict[str, Any], fetched: dict[str, Any]) -> dict[str, Any]:
    """合并抓取的数据到 payload"""
    merged = dict(payload)
    existing_tasks = merged.get("tasks") if isinstance(merged.get("tasks"), list) else []
    fetched_tasks = fetched.get("tasks") if isinstance(fetched.get("tasks"), list) else []
    merged["tasks"] = [*existing_tasks, *fetched_tasks]

    # 更新汇报人
    if fetched.get("reporter") and not merged.get("reporter"):
        merged["reporter"] = fetched["reporter"]

    # 更新报告日期
    if fetched.get("report_date"):
        merged.setdefault("meta", {})
        merged["meta"].setdefault("date", fetched["report_date"])

    return merged


# =============================================================================
# 统计与分析
# =============================================================================

def stats(tasks: list[dict[str, Any]]) -> dict[str, int]:
    """统计任务状态分布"""
    result = {"total": len(tasks), "completed": 0, "in_progress": 0, "pending": 0, "blocked": 0}
    for task in tasks:
        status = norm_status(task.get("status"))
        if status == "completed":
            result["completed"] += 1
        elif status == "in_progress":
            result["in_progress"] += 1
        elif status in {"blocked", "delayed"}:
            result["blocked"] += 1
        else:
            result["pending"] += 1
    return result


def project_stats(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """按项目分组统计"""
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for task in tasks:
        grouped[text(task.get("project"), "未标注项目")].append(task)
    rows = []
    for project, items in grouped.items():
        counts = stats(items)
        rows.append({
            "project": project,
            "total": counts["total"],
            "completed": counts["completed"],
            "in_progress": counts["in_progress"],
            "pending": counts["pending"],
            "blocked": counts["blocked"],
            "key_items": "；".join(text(item.get("title"), "未命名任务") for item in items[:3]),
        })
    return sorted(rows, key=lambda item: (-item["total"], item["project"]))


def grouped_tasks(tasks: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """按状态分组任务"""
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for task in tasks:
        status = norm_status(task.get("status"))
        if status in {"blocked", "delayed"}:
            groups["blocked_delayed"].append(task)
        elif status == "completed":
            groups["completed"].append(task)
        elif status == "in_progress":
            groups["in_progress"].append(task)
        else:
            groups["pending_followup"].append(task)
    return groups


def task_ref(task: dict[str, Any]) -> str:
    """获取任务引用编号"""
    ref = text(task.get("ref"))
    return ref or "-"


# =============================================================================
# 重点任务选择
# =============================================================================

def choose_key_tasks(tasks: list[dict[str, Any]], max_count: int = 5) -> list[dict[str, Any]]:
    """选择重点任务

    规则：
    只选择 is_key_task 标记为 True 的任务（优先级 A/S 或影响度高）。
    """
    return [task for task in tasks if task.get("is_key_task")][:max_count]


# =============================================================================
# Markdown 报告生成
# =============================================================================

def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    """生成 Markdown 表格"""
    if not rows:
        return "_暂无记录_\n"
    output = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    output.extend("| " + " | ".join(cell.replace("\n", "<br>") if cell else "-" for cell in row) + " |" for row in rows)
    return "\n".join(output) + "\n"


def render_markdown(payload: dict[str, Any], tasks: list[dict[str, Any]], reporter_name: str) -> str:
    """生成 Markdown 格式日报

    不包含数据来源概览和来源地址信息。
    """
    meta = payload.get("meta", {})
    report_date = text(meta.get("date"), date.today().isoformat())
    title = text(meta.get("title"), "工作日报")
    inferred_subject = text(tasks[0].get("project")) if tasks else ""
    subject = text(meta.get("subject") or meta.get("project") or meta.get("team") or meta.get("person") or inferred_subject, "-")
    counts = stats(tasks)
    groups = grouped_tasks(tasks)
    project_rows = project_stats(tasks)
    key_tasks = choose_key_tasks(tasks)
    tomorrow = payload.get("tomorrow_plan") or []
    risks = payload.get("risks") or [task for task in tasks if text(task.get("risk")) or norm_status(task.get("status")) in {"blocked", "delayed"}]

    default_summary = (
        "未获取到结构化工作记录，请补充文档导出、MCP 查询结果或手动工作内容后重新生成日报。" if not tasks
        else "今日工作按计划推进，已完成事项和待跟进内容已整理，后续将围绕未完成任务和风险事项持续推进。"
    )
    summary = text(payload.get("summary"), default_summary)

    lines = [
        f"# {title}",
        "",
        f"> 日期：{report_date}",
        f"> 汇报人：{reporter_name or DEFAULT_REPORTER}",
        f"> 项目：{subject}",
        "",
        "## 一、今日概览",
        "",
        markdown_table(
            ["指标", "数量"],
            [
                ["总任务数", str(counts["total"])],
                ["已完成", str(counts["completed"])],
                ["进行中", str(counts["in_progress"])],
                ["待跟进", str(counts["pending"])],
                ["阻塞/延期", str(counts["blocked"])],
            ],
        ),
        f"今日整体进展：{text(payload.get('overview'), summary)}",
        "",
        "## 二、按项目汇总",
        "",
        markdown_table(
            ["项目", "总数", "已完成", "进行中", "待跟进", "阻塞/延期", "主要事项"],
            [
                [
                    row["project"], str(row["total"]), str(row["completed"]),
                    str(row["in_progress"]), str(row["pending"]), str(row["blocked"]),
                    row["key_items"],
                ]
                for row in project_rows
            ],
        ),
        "## 三、今日任务完成情况",
        "",
    ]

    # 各状态任务分组
    sections = [
        ("已完成", groups["completed"], ["任务", "来源", "进展说明", "产出/结果", "编号/链接"]),
        ("进行中", groups["in_progress"], ["任务", "来源", "进展说明", "下一步", "编号/链接"]),
        ("待跟进", groups["pending_followup"], ["任务", "来源", "待跟进事项", "负责人", "编号/链接"]),
        ("阻塞/延期", groups["blocked_delayed"], ["任务", "来源", "原因/风险", "待解决事项", "编号/链接"]),
    ]

    for heading, items, headers in sections:
        lines.extend([f"### {heading}", ""])
        if heading == "已完成":
            rows = [
                [text(t.get("title"), "未命名任务"), text(t.get("source"), "-"),
                 text(t.get("today_progress"), "-"), text(t.get("result"), "-"), task_ref(t)]
                for t in items
            ]
        elif heading == "进行中":
            rows = [
                [text(t.get("title"), "未命名任务"), text(t.get("source"), "-"),
                 text(t.get("today_progress"), "-"), text(t.get("next_step"), "-"), task_ref(t)]
                for t in items
            ]
        elif heading == "待跟进":
            rows = [
                [text(t.get("title"), "未命名任务"), text(t.get("source"), "-"),
                 text(t.get("next_step") or t.get("today_progress"), "-"), text(t.get("owner"), "-"), task_ref(t)]
                for t in items
            ]
        else:
            rows = [
                [text(t.get("title"), "未命名任务"), text(t.get("source"), "-"),
                 text(t.get("risk"), "-"), text(t.get("next_step"), "-"), task_ref(t)]
                for t in items
            ]
        lines.extend([markdown_table(headers, rows), ""])

    # 重点任务
    lines.extend(["## 四、重点任务", ""])
    if key_tasks:
        for idx, task in enumerate(key_tasks, start=1):
            priority = text(task.get("priority"), "-")
            impact = text(task.get("impact"), "-")
            importance_reason_parts = []
            if priority in ("A", "S", "a", "s"):
                importance_reason_parts.append(f"优先级 {priority.upper()} 级")
            if impact == "高":
                importance_reason_parts.append(f"影响度：{impact}")
            if norm_status(task.get("status")) in ("blocked", "delayed"):
                importance_reason_parts.append("当前阻塞/延期")
            importance = "；".join(importance_reason_parts) if importance_reason_parts else "根据优先级、影响范围或风险程度识别为重点任务。"

            lines.extend([
                f"{idx}. **{text(task.get('title'), '未命名任务')}**",
                f"   - 重要性：{importance}",
                f"   - 当前进展：{text(task.get('today_progress'), '-')}",
                f"   - 关键产出：{text(task.get('result'), '暂未形成明确产出')}",
                f"   - 风险/依赖：{text(task.get('risk'), '暂无明显风险')}",
                f"   - 后续动作：{text(task.get('next_step'), '-')}",
                "",
            ])
    else:
        lines.extend(["暂无可识别重点任务。", ""])

    # 问题与风险
    lines.extend(["## 五、问题与风险", ""])
    if risks:
        for item in risks:
            if isinstance(item, dict):
                lines.append(f"- [{text(item.get('source'), '-')}] {text(item.get('title'), '未命名任务')}：{text(item.get('risk'), text(item.get('next_step'), '需继续跟进'))}")
            else:
                lines.append(f"- {text(item)}")
    else:
        lines.append("- 暂无明显风险")

    # 明日计划
    lines.extend(["", "## 六、明日计划", ""])
    if tomorrow:
        for idx, item in enumerate(tomorrow, start=1):
            if isinstance(item, dict):
                plan_date = text(item.get("plan_date"), "")
                plan_date_str = f"（计划：{plan_date}）" if plan_date else ""
                lines.append(f"{idx}. {text(item.get('next_step') or item.get('title'), '继续推进相关任务')}{plan_date_str}")
            else:
                lines.append(f"{idx}. {text(item)}")
    else:
        lines.append("1. 暂无明确明日计划")

    # 总结
    lines.extend(["", "## 七、总结", "", summary, ""])
    return "\n".join(lines)


# =============================================================================
# HTML 报告生成
# =============================================================================

def render_task_cards(tasks: list[dict[str, Any]]) -> str:
    """渲染任务卡片 HTML"""
    if not tasks:
        return '<p class="text-sm text-slate-500">暂无记录</p>'
    cards = []
    for task in tasks:
        status = norm_status(task.get("status"))
        is_key = task.get("is_key_task", False)
        key_badge = '<span class="rounded-full bg-amber-100 px-2 py-0.5 text-xs font-medium text-amber-700">重点</span>' if is_key else ""
        cards.append(f"""
        <article class="rounded-lg border border-slate-200 bg-white p-4">
          <div class="flex flex-wrap items-start justify-between gap-2">
            <h3 class="font-semibold text-slate-900">{esc(task.get("title") or "未命名任务")}</h3>
            <div class="flex gap-1">{key_badge}<span class="rounded-full px-2.5 py-1 text-xs font-medium {STATUS_CLASS[status]}">{STATUS_LABELS[status]}</span></div>
          </div>
          <div class="mt-2 flex flex-wrap gap-2 text-xs">
            <span class="rounded-full border border-slate-200 bg-slate-100 px-2 py-1 text-slate-700">{esc(task.get("source") or "未标注来源")}</span>
            <span class="rounded-full border border-slate-200 px-2 py-1 text-slate-600">{esc(task_ref(task))}</span>
          </div>
          <p class="mt-3 text-sm text-slate-700">{esc(task.get("today_progress") or task.get("description") or "-")}</p>
          <p class="mt-2 text-sm text-slate-600"><span class="font-medium">产出/下一步：</span>{esc(task.get("result") or task.get("next_step") or "-")}</p>
        </article>
        """)
    return "\n".join(cards)


def _render_section_tasks(tasks: list[dict[str, Any]], section_id: str, title: str, color_theme: str) -> str:
    """渲染按状态分组的分区任务卡片"""
    if not tasks:
        return f"""<div id="{section_id}" class="mb-4 rounded-lg border border-slate-200 bg-white p-5">
      <h3 class="text-lg font-semibold text-slate-900 flex items-center gap-2">
        <span class="w-3 h-3 rounded-full {color_theme}"></span>{title}
        <span class="text-sm font-normal text-slate-400">({len(tasks)})</span>
      </h3>
      <p class="mt-3 text-sm text-slate-500">暂无记录</p>
    </div>"""
    cards = render_task_cards(tasks)
    return f"""<div id="{section_id}" class="mb-4 rounded-lg border border-slate-200 bg-white p-5">
      <h3 class="text-lg font-semibold text-slate-900 flex items-center gap-2">
        <span class="w-3 h-3 rounded-full {color_theme}"></span>{title}
        <span class="text-sm font-normal text-slate-400">({len(tasks)})</span>
      </h3>
      <div class="mt-3 grid gap-3">{cards}</div>
    </div>"""


def render_html(payload: dict[str, Any], tasks: list[dict[str, Any]], reporter_name: str) -> str:
    """生成 HTML 格式日报 - 带左侧索引导航栏

    不包含数据来源概览和来源地址信息。
    """
    meta = payload.get("meta", {})
    report_date = text(meta.get("date"), date.today().isoformat())
    title = text(meta.get("title"), "工作日报")
    inferred_subject = text(tasks[0].get("project")) if tasks else ""
    subject = text(meta.get("subject") or meta.get("project") or meta.get("team") or meta.get("person") or inferred_subject, "-")
    counts = stats(tasks)
    groups = grouped_tasks(tasks)
    project_rows = project_stats(tasks)
    key_tasks = choose_key_tasks(tasks)
    tomorrow = payload.get("tomorrow_plan") or []
    risks = payload.get("risks") or [task for task in tasks if text(task.get("risk")) or norm_status(task.get("status")) in {"blocked", "delayed"}]

    default_summary = (
        "未获取到结构化工作记录，请补充文档导出、MCP 查询结果或手动工作内容后重新生成日报。" if not tasks
        else "今日工作按计划推进，已完成事项和待跟进内容已整理，后续将围绕未完成任务和风险事项持续推进。"
    )
    summary = text(payload.get("summary"), default_summary)

    # 统计卡片
    stat_cards = [
        ("总任务数", counts["total"], "bg-slate-900 text-white"),
        ("已完成", counts["completed"], "bg-emerald-600 text-white"),
        ("进行中", counts["in_progress"], "bg-blue-600 text-white"),
        ("待跟进", counts["pending"], "bg-amber-500 text-white"),
        ("阻塞/延期", counts["blocked"], "bg-rose-600 text-white"),
    ]
    stat_html = "\n".join(
        f'<div class="rounded-lg {cls} p-4"><p class="text-sm opacity-85">{label}</p><p class="mt-2 text-3xl font-semibold">{value}</p></div>'
        for label, value, cls in stat_cards
    )

    # 项目汇总表
    project_html = "\n".join(
        f'<tr class="border-t border-slate-200"><td class="py-2 pr-4 font-medium">{esc(row["project"])}</td>'
        f'<td class="py-2 pr-4">{row["total"]}</td>'
        f'<td class="py-2 pr-4 text-emerald-700">{row["completed"]}</td>'
        f'<td class="py-2 pr-4 text-blue-700">{row["in_progress"]}</td>'
        f'<td class="py-2 pr-4 text-amber-700">{row["pending"]}</td>'
        f'<td class="py-2 pr-4 text-rose-700">{row["blocked"]}</td>'
        f'<td class="py-2 text-slate-600">{esc(row["key_items"])}</td></tr>'
        for row in project_rows
    ) or '<tr class="border-t border-slate-200"><td colspan="7" class="py-3 text-slate-500">暂无项目记录</td></tr>'

    # 重点任务卡片
    key_html = render_task_cards(key_tasks)

    # 风险列表
    risk_html = "\n".join(
        f'<li>{esc(item.get("title") if isinstance(item, dict) else item)}：{esc(item.get("risk") or item.get("next_step") if isinstance(item, dict) else "")}</li>'
        for item in risks
    ) or "<li>暂无明显风险</li>"

    # 明日计划
    tomorrow_html = "\n".join(
        f'<li>{esc((item.get("next_step") or item.get("title")) if isinstance(item, dict) else item)}'
        f'{"（计划：" + esc(item.get("plan_date")) + "）" if isinstance(item, dict) and item.get("plan_date") else ""}</li>'
        for item in tomorrow
    ) or "<li>暂无明确明日计划</li>"

    # 分类任务卡片
    completed_html = _render_section_tasks(groups["completed"], "section-completed", "已完成", "bg-emerald-500")
    in_progress_html = _render_section_tasks(groups["in_progress"], "section-in-progress", "进行中", "bg-blue-500")
    pending_html = _render_section_tasks(groups["pending_followup"], "section-pending", "待跟进", "bg-amber-500")
    blocked_html = _render_section_tasks(groups["blocked_delayed"], "section-blocked", "阻塞/延期", "bg-rose-500")

    # 导航项配置
    nav_items = [
        ("nav-overview", "section-overview", "bg-slate-700", "今日概览"),
        ("nav-projects", "section-projects", "bg-indigo-500", "按项目汇总"),
        ("nav-tasks", "section-tasks", "bg-slate-500", "任务完成情况"),
        ("nav-completed", "section-completed", "bg-emerald-500", "├ 已完成"),
        ("nav-in-progress", "section-in-progress", "bg-blue-500", "├ 进行中"),
        ("nav-pending", "section-pending", "bg-amber-500", "├ 待跟进"),
        ("nav-blocked", "section-blocked", "bg-rose-500", "├ 阻塞/延期"),
        ("nav-key", "section-key", "bg-violet-500", "重点任务"),
        ("nav-risks", "section-risks", "bg-rose-400", "问题与风险"),
        ("nav-tomorrow", "section-tomorrow", "bg-indigo-400", "明日计划"),
        ("nav-summary", "section-summary", "bg-slate-700", "总结"),
    ]
    nav_html = "\n".join(
        f"""          <button onclick="scrollToSection('{target}')" data-nav="{nav_id}" class="nav-btn group w-full flex items-center gap-2 px-3 py-2 rounded-lg bg-white/5 hover:bg-slate-100 transition-all duration-200 cursor-pointer border border-transparent hover:border-slate-200 text-left">
            <span class="w-2 h-2 rounded-full {dot_color} flex-shrink-0"></span>
            <span class="text-slate-600 group-hover:text-slate-900 text-xs leading-tight">{label}</span>
          </button>"""
        for nav_id, target, dot_color, label in nav_items
    )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <script src="https://cdn.tailwindcss.com"></script>
  <title>{esc(title)}</title>
  <style>
    html {{ scroll-behavior: smooth; scroll-padding-top: 20px; }}
    .nav-btn.nav-active {{
      background: rgb(241 245 249) !important;
      border-color: rgb(203 213 225) !important;
      font-weight: 600;
    }}
    .nav-btn.nav-active span:last-child {{ color: rgb(15 23 42) !important; }}
    .sidebar {{ transition: transform 0.3s ease; }}
    @media (max-width: 1024px) {{
      .sidebar {{ transform: translateX(-100%); position: fixed; z-index: 100; }}
      .sidebar.open {{ transform: translateX(0); }}
      .main-content {{ margin-left: 0 !important; }}
    }}
    @media print {{
      .sidebar {{ display: none !important; }}
      .main-content {{ margin-left: 0 !important; }}
      .mobile-menu-btn {{ display: none !important; }}
    }}
    .fade-in {{ animation: fadeIn 0.4s ease-out forwards; }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  </style>
</head>
<body class="bg-slate-50 text-slate-900 min-h-screen">

  <!-- 移动端菜单按钮 -->
  <button onclick="toggleSidebar()" class="mobile-menu-btn fixed top-4 left-4 z-50 lg:hidden bg-white rounded-lg shadow-md p-2 border border-slate-200" aria-label="菜单">
    <svg class="w-6 h-6 text-slate-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/>
    </svg>
  </button>

  <!-- 移动端遮罩 -->
  <div id="sidebar-overlay" onclick="toggleSidebar()" class="fixed inset-0 bg-black/30 z-40 hidden lg:hidden"></div>

  <div class="flex min-h-screen">
    <!-- 左侧导航栏 -->
    <aside id="sidebar" class="sidebar fixed left-0 top-0 h-full w-56 bg-white border-r border-slate-200 z-50 overflow-y-auto lg:translate-x-0">
      <div class="p-4">
        <div class="mb-5 pb-4 border-b border-slate-100">
          <h2 class="text-base font-bold text-slate-800">📋 日报导航</h2>
          <p class="text-xs text-slate-400 mt-1">{esc(report_date)}</p>
          <p class="text-xs text-slate-400">{esc(subject)}</p>
        </div>
        <nav class="space-y-1">
{nav_html}
        </nav>
        <div class="mt-6 pt-4 border-t border-slate-100">
          <p class="text-xs text-slate-400">汇报人：{esc(reporter_name or DEFAULT_REPORTER)}</p>
        </div>
      </div>
    </aside>

    <!-- 右侧主内容区 -->
    <main class="main-content ml-56 flex-1 px-6 py-6 max-w-5xl">
      <!-- 页面头部 -->
      <header class="mb-6 fade-in">
        <p class="text-sm font-medium text-slate-500">{esc(report_date)} · {esc(subject)}</p>
        <h1 class="mt-2 text-3xl font-semibold tracking-normal text-slate-900">{esc(title)}</h1>
        <p class="mt-1 text-sm text-slate-500">汇报人：{esc(reporter_name or DEFAULT_REPORTER)}</p>
        <p class="mt-3 max-w-3xl text-slate-600">{esc(payload.get("overview") or summary)}</p>
      </header>

      <!-- 一、今日概览 -->
      <section id="section-overview" class="fade-in">
        <div class="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">{stat_html}</div>
      </section>

      <!-- 二、按项目汇总 -->
      <section id="section-projects" class="mt-6 fade-in rounded-lg border border-slate-200 bg-white p-5">
        <h2 class="text-lg font-semibold text-slate-900 flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-indigo-500"></span>按项目汇总
        </h2>
        <div class="mt-3 overflow-x-auto">
          <table class="min-w-full text-left text-sm">
            <thead class="text-slate-500"><tr>
              <th class="py-2 pr-4">项目</th><th class="py-2 pr-4">总数</th>
              <th class="py-2 pr-4">已完成</th><th class="py-2 pr-4">进行中</th>
              <th class="py-2 pr-4">待跟进</th><th class="py-2 pr-4">阻塞/延期</th>
              <th class="py-2">主要事项</th>
            </tr></thead>
            <tbody>{project_html}</tbody>
          </table>
        </div>
      </section>

      <!-- 三、今日任务完成情况 -->
      <section id="section-tasks" class="mt-6 fade-in">
        <h2 class="text-lg font-semibold text-slate-900 mb-3 flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-slate-500"></span>今日任务完成情况
        </h2>
        {completed_html}
        {in_progress_html}
        {pending_html}
        {blocked_html}
      </section>

      <!-- 四、重点任务 -->
      <section id="section-key" class="mt-6 fade-in">
        <h2 class="text-lg font-semibold text-slate-900 flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-violet-500"></span>重点任务
        </h2>
        <div class="mt-3 grid gap-3 md:grid-cols-2">{key_html}</div>
      </section>

      <!-- 五、问题与风险 -->
      <section id="section-risks" class="mt-6 fade-in rounded-lg border border-rose-100 border-l-4 border-l-rose-400 bg-rose-50 p-5">
        <h2 class="text-lg font-semibold text-rose-950 flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-rose-400"></span>问题与风险
        </h2>
        <ul class="mt-3 list-disc space-y-2 pl-5 text-sm text-rose-950">{risk_html}</ul>
      </section>

      <!-- 六、明日计划 -->
      <section id="section-tomorrow" class="mt-6 fade-in rounded-lg border border-slate-200 bg-white p-5">
        <h2 class="text-lg font-semibold text-slate-900 flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-indigo-400"></span>明日计划
        </h2>
        <ol class="mt-3 list-decimal space-y-2 pl-5 text-sm text-slate-700">{tomorrow_html}</ol>
      </section>

      <!-- 七、总结 -->
      <section id="section-summary" class="mt-6 fade-in rounded-lg bg-slate-900 p-5 text-white">
        <h2 class="text-lg font-semibold flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-slate-400"></span>总结
        </h2>
        <p class="mt-3 text-sm leading-6 text-slate-100">{esc(summary)}</p>
      </section>

      <footer class="mt-8 text-center text-sm text-slate-400">
        由 daily-report-generator 生成 | 汇报人：{esc(reporter_name or DEFAULT_REPORTER)} | 日期：{esc(report_date)}
      </footer>
    </main>
  </div>

  <script>
    // 侧边栏切换（移动端）
    function toggleSidebar() {{
      const sidebar = document.getElementById('sidebar');
      const overlay = document.getElementById('sidebar-overlay');
      sidebar.classList.toggle('open');
      overlay.classList.toggle('hidden');
    }}

    // 平滑滚动 + 高亮导航
    function scrollToSection(sectionId) {{
      const element = document.getElementById(sectionId);
      if (!element) return;
      element.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
      // 移动端关闭侧边栏
      if (window.innerWidth < 1024) toggleSidebar();
    }}

    // Intersection Observer 自动高亮当前导航
    const sectionIds = ['section-overview','section-projects','section-tasks',
      'section-completed','section-in-progress','section-pending','section-blocked',
      'section-key','section-risks','section-tomorrow','section-summary'];
    const navMap = {{
      'section-overview': 'nav-overview', 'section-projects': 'nav-projects',
      'section-tasks': 'nav-tasks', 'section-completed': 'nav-completed',
      'section-in-progress': 'nav-in-progress', 'section-pending': 'nav-pending',
      'section-blocked': 'nav-blocked', 'section-key': 'nav-key',
      'section-risks': 'nav-risks', 'section-tomorrow': 'nav-tomorrow',
      'section-summary': 'nav-summary'
    }};

    const observer = new IntersectionObserver((entries) => {{
      entries.forEach(entry => {{
        if (entry.isIntersecting) {{
          document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('nav-active'));
          const navId = navMap[entry.target.id];
          if (navId) {{
            const navBtn = document.querySelector(`[data-nav="${{navId}}"]`);
            if (navBtn) navBtn.classList.add('nav-active');
          }}
        }}
      }});
    }}, {{ rootMargin: '-10% 0px -70% 0px', threshold: 0 }});

    sectionIds.forEach(id => {{
      const el = document.getElementById(id);
      if (el) observer.observe(el);
    }});

    // 淡入动画
    document.querySelectorAll('.fade-in').forEach((el, index) => {{
      el.style.animationDelay = `${{index * 0.05}}s`;
    }});
  </script>
</body>
</html>
"""


# =============================================================================
# 主流程
# =============================================================================

def filter_tasks_by_reporter(tasks: list[dict[str, Any]], reporter_name: str) -> list[dict[str, Any]]:
    """根据汇报人筛选任务（匹配处理责任人）"""
    if not reporter_name:
        return tasks
    filtered = [task for task in tasks if reporter_name in text(task.get("owner"), "")]
    return filtered if filtered else tasks


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""使用示例:

  # 从管道输入（推荐，不产生中间文件）：
  echo '{"meta":{...},"tasks":[...]}' | python3 scripts/generate_daily_report.py - --config config.json

  # 从 JSON 文件输入：
  python3 scripts/generate_daily_report.py input.json --config config.json

  # 自动抓取数据源（需 config 中正确配置）：
  python3 scripts/generate_daily_report.py --config config.json --fetch-sources --report-date 2026-05-24

  # 生成配置模板：
  python3 scripts/generate_daily_report.py --init-config ./config.json
""",
    )
    parser.add_argument(
        "input", type=str, nargs="?",
        help="日报 JSON 文件路径，或 '-' 从标准输入读取；与 --fetch-sources 互斥时可为空"
    )
    parser.add_argument(
        "--config", type=Path,
        help="配置文件 JSON 路径（推荐：从该文件读取 reporter 和 output.path）"
    )
    parser.add_argument(
        "--out-dir", type=Path,
        help=f"输出目录（可选；优先使用 config 中的 output.path，默认: {DEFAULT_OUTPUT_DIR}）"
    )
    parser.add_argument(
        "--fetch-sources", action="store_true",
        help="先抓取配置的数据源再生成报告（需要 --config）"
    )
    parser.add_argument(
        "--report-date", default=date.today().isoformat(),
        help="报告日期 (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--init-config", type=Path,
        help="写入配置模板到指定路径并退出"
    )
    args = parser.parse_args()

    # 写入配置模板
    if args.init_config:
        write_config_template(args.init_config)
        print(f"配置模板已写入: {args.init_config}")
        return

    # 确定是否从 stdin 读取
    from_stdin = args.input == "-"
    has_input_file = args.input and not from_stdin

    # 加载配置
    config = load_config(args.config)

    # 互斥检查
    if args.fetch_sources and from_stdin:
        parser.error("--fetch-sources 与 stdin 输入互斥，请选择其中一种方式")

    if not config and not args.input and not args.fetch_sources:
        print("提示: 推荐使用 --config 指定配置文件，支持以下模式：")
        print(f"  1. 管道输入: echo '{{...}}' | python3 {__file__} - --config config.json")
        print(f"  2. 文件输入: python3 {__file__} input.json --config config.json")
        print(f"  3. 自动抓取: python3 {__file__} --config config.json --fetch-sources --report-date {args.report_date}")
        print(f"  4. 生成模板: python3 {__file__} --init-config ./config.json")
        return

    # 加载或初始化 payload
    if args.fetch_sources:
        if not config:
            parser.error("--fetch-sources 需要 --config 参数")
        payload = merge_source_payload(
            {"meta": {"date": args.report_date}, "tasks": []},
            fetch_configured_sources(config, args.report_date)
        )
    elif from_stdin:
        payload = load_payload(None, from_stdin=True)
    elif has_input_file:
        payload = load_payload(Path(args.input))
    else:
        payload = {"meta": {"date": args.report_date}, "tasks": []}

    payload.setdefault("meta", {})
    payload["meta"].setdefault("date", args.report_date)

    # 提取汇报人
    reporter_name = ""
    if config:
        reporter_config = config.get("reporter", {})
        if isinstance(reporter_config, dict):
            reporter_name = text(reporter_config.get("name"), "")
    if not reporter_name:
        reporter_name = text(payload.get("reporter"), "")
    if not reporter_name:
        reporter_name = DEFAULT_REPORTER

    # 任务列表
    all_tasks = [task for task in payload.get("tasks", []) if isinstance(task, dict)]

    # 数据源已由 config 限定；日报默认使用配置数据源在查询日期内的全部任务
    reporter_tasks = all_tasks
    report_date = args.report_date
    today_tasks = reporter_tasks

    # 生成明日计划
    plan_tasks = _generate_tomorrow_plan(reporter_tasks, report_date)
    payload["tomorrow_plan"] = plan_tasks if plan_tasks else [
        {"title": t.get("title", "继续推进相关任务"), "next_step": t.get("next_step", "")}
        for t in reporter_tasks if norm_status(t.get("status")) != "completed"
    ]

    # 更新元信息
    payload["meta"]["reporter"] = reporter_name

    # 获取输出目录：config.output.path > --out-dir > 默认值
    out_dir = args.out_dir
    if not out_dir and config:
        output_config = config.get("output", {})
        if isinstance(output_config, dict):
            output_path = text(output_config.get("path") or output_config.get("directory"))
            if output_path:
                out_dir = Path(output_path)
    if not out_dir:
        out_dir = Path(DEFAULT_OUTPUT_DIR)

    # 输出路径层级：{output.path}/{汇报人}_工作日报/{日期文件夹}/
    # 例如：/Users/mac/WinCode/output/丁立建_工作日报/2026-05-15/
    date_folder = out_dir / f"{reporter_name}_工作日报" / report_date
    date_folder.mkdir(parents=True, exist_ok=True)

    # 生成输出文件名：汇报人_日报日期_日报
    date_str = report_date.replace("-", "")
    filename_base = f"{reporter_name}_{date_str}_日报"

    # 确定输出格式
    formats = ["md", "html"]
    if config:
        output_config = config.get("output", {})
        if isinstance(output_config, dict) and output_config.get("formats"):
            formats = output_config["formats"]

    # 写入报告
    outputs = []
    if "md" in formats:
        md_path = date_folder / f"{filename_base}.md"
        md_path.write_text(render_markdown(payload, today_tasks, reporter_name), encoding="utf-8")
        outputs.append(md_path)
    if "html" in formats:
        html_path = date_folder / f"{filename_base}.html"
        html_path.write_text(render_html(payload, today_tasks, reporter_name), encoding="utf-8")
        outputs.append(html_path)

    # 清理旧的中间 JSON 文件（如果存在）
    for pattern in ["daily_payload_*.json", "daily_export_*.json"]:
        for old_file in Path.cwd().glob(pattern):
            try:
                old_file.unlink()
            except OSError:
                pass

    # 输出生成信息
    completed_count = sum(1 for t in today_tasks if norm_status(t.get("status")) == "completed")
    in_progress_count = sum(1 for t in today_tasks if norm_status(t.get("status")) == "in_progress")
    key_count = sum(1 for t in today_tasks if t.get("is_key_task"))
    plan_count = len(plan_tasks)

    print(f"日报生成完成：")
    for p in outputs:
        print(f"  - {p}")
    print(f"  汇报人: {reporter_name}")
    print(f"  日报日期: {report_date}")
    print(f"  任务统计: 总 {len(today_tasks)} 条 (已完成 {completed_count}, 进行中 {in_progress_count})")
    print(f"  重点任务: {key_count} 条")
    print(f"  明日计划: {plan_count} 条")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"daily-report-generator 失败: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
