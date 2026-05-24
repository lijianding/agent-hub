#!/usr/bin/env python3
"""Generate weekly_report.md and weekly_report.html from normalized JSON.

Output file naming: {汇报人}_{项目名称}_周报_{开始日期}-{结束日期}.{md/html}

Modes:
  1. JSON input:  python generate_weekly_report.py input.json --out-dir output
  2. Auto-fetch:  python generate_weekly_report.py --fetch-sources --config config.json --out-dir output
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date, timedelta


DONE = {"已完成", "本周完成", "已关闭", "已解决", "已上线", "已验证", "已交付"}
IN_PROGRESS = {"推进中", "开发中", "处理中", "联调中", "测试中", "评审中"}
NEXT = {"下周待跟进", "待确认", "待评审", "待上线", "待验证", "待排期"}
BLOCKED = {"阻塞", "延期", "阻塞/延期", "有风险"}
UNKNOWN_PROJECT = "未明确项目"


def parse_period_dates(period_str):
    """Parse period string like '2026-05-19 至 2026-05-24' and return (start, end) as YYYYMMDD."""
    if not period_str:
        return ("", "")
    # Try different formats
    match = re.search(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})\s*[至到~-]+\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2})', period_str)
    if match:
        start = match.group(1).replace('-', '').replace('/', '')
        end = match.group(2).replace('-', '').replace('/', '')
        return (start, end)
    # Try single date format
    match = re.search(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})', period_str)
    if match:
        date = match.group(1).replace('-', '').replace('/', '')
        return (date, date)
    return ("", "")


def generate_filename(data, tasks):
    """Generate filename base: {汇报人}_{项目名称}_周报_{开始日期}-{结束日期}"""
    person = text(data.get("person"), "")
    if not person:
        # Try to infer from owner field
        owners = [text(task.get("owner"), "") for task in tasks if task.get("owner")]
        person = owners[0] if owners else "未知"

    project = infer_report_project(data, tasks)
    # Clean project name for filename (remove special chars)
    project_clean = re.sub(r'[^\w\u4e00-\u9fff]', '', project)[:30]

    period = text(data.get("period"), "")
    start_date, end_date = parse_period_dates(period)

    if start_date and end_date:
        date_range = f"{start_date}-{end_date}"
    else:
        date_range = "未知日期"

    filename_base = f"{person}_{project_clean}_周报_{date_range}"
    return filename_base


def text(value, default="未明确"):
    if value is None:
        return default
    if isinstance(value, list):
        return "、".join(str(item) for item in value if str(item).strip()) or default
    value = str(value).strip()
    return value or default


def status_bucket(status):
    status = text(status, "")
    if any(word in status for word in DONE):
        return "done"
    if any(word in status for word in BLOCKED):
        return "blocked"
    if any(word in status for word in NEXT):
        return "next"
    if any(word in status for word in IN_PROGRESS):
        return "progress"
    return "other"


def merge_config(data, config_path):
    if not config_path or not config_path.exists():
        return data
    config = json.loads(config_path.read_text(encoding="utf-8"))
    merged = dict(config)
    merged.update(data)
    for key in ("tencent_doc_urls", "kingsoft_doc_urls", "mcp_sources"):
        merged[key] = data.get(key) or config.get(key) or []
    for key in ("default_person", "default_team", "default_project"):
        target_key = key.replace("default_", "")
        merged[target_key] = data.get(target_key) or data.get(key) or config.get(key, "")
    return merged


def task_project(task, fallback=""):
    candidates = [
        task.get("project"),
        task.get("hospital"),
        task.get("customer"),
        task.get("客户"),
        task.get("医院"),
        task.get("项目名称"),
        fallback,
    ]
    for candidate in candidates:
        value = text(candidate, "")
        if value:
            return value
    return UNKNOWN_PROJECT


def infer_report_project(data, tasks):
    explicit = text(data.get("project"), "")
    if explicit:
        return explicit
    projects = [task_project(task, "") for task in tasks]
    known = [project for project in projects if project != UNKNOWN_PROJECT]
    if not known:
        return text(data.get("default_project"), "")
    counts = Counter(known)
    if len(counts) == 1:
        return known[0]
    return "多项目工作周报"


def project_stats(tasks, fallback_project=""):
    grouped = defaultdict(list)
    for task in tasks:
        grouped[task_project(task, fallback_project)].append(task)
    rows = []
    for project, items in sorted(grouped.items(), key=lambda item: item[0]):
        stats = build_stats(items)
        highlights = []
        for task in choose_key_tasks(items)[:3]:
            summary = text(task.get("result"), "") or text(task.get("progress"), "")
            if summary:
                highlights.append(f"{text(task.get('name'))}: {summary}")
        rows.append({"project": project, "tasks": items, "stats": stats, "summary": "；".join(highlights) or "本周有任务记录，暂无明确重点描述"})
    return rows


def link_ref(task):
    ref = text(task.get("ref"), "")
    link = text(task.get("link"), "")
    if ref and link:
        return f"[{ref}]({link})"
    return ref or link or "未提供"


def html_ref(task):
    ref = html.escape(text(task.get("ref"), ""))
    link = html.escape(text(task.get("link"), ""))
    if ref and link:
        return f'<a class="text-blue-700 underline" href="{link}">{ref}</a>'
    if link:
        return f'<a class="text-blue-700 underline" href="{link}">{link}</a>'
    return ref or "未提供"


def build_stats(tasks):
    buckets = [status_bucket(task.get("status")) for task in tasks]
    return {
        "total": len(tasks),
        "done": buckets.count("done"),
        "progress": buckets.count("progress"),
        "next": buckets.count("next"),
        "blocked": buckets.count("blocked"),
    }


def choose_key_tasks(tasks):
    scored = []
    for task in tasks:
        score = 0
        priority = text(task.get("priority"), "")
        if "高" in priority or priority.lower() in {"high", "p0", "p1"}:
            score += 3
        if text(task.get("result"), ""):
            score += 2
        if text(task.get("risk"), ""):
            score += 2
        if text(task.get("collaborators"), "") != "未明确":
            score += 1
        if status_bucket(task.get("status")) == "done":
            score += 1
        scored.append((score, task))
    return [task for _, task in sorted(scored, key=lambda item: item[0], reverse=True)[:6]]


def md_table_row(values):
    return "| " + " | ".join(text(value).replace("\n", "<br>") for value in values) + " |"


def render_markdown(data):
    tasks = data.get("tasks", [])
    sources = data.get("sources", [])
    stats = build_stats(tasks)
    title = text(data.get("title"), "工作周报")
    period = text(data.get("period"), "按可用数据推断的周报周期")
    report_project = infer_report_project(data, tasks)
    subject = " / ".join(v for v in [report_project, text(data.get("team"), ""), text(data.get("person"), "")] if v)
    source_names = "、".join(text(src.get("name"), "") for src in sources) or "用户提供内容"
    configured_docs = data.get("tencent_doc_urls", []) + data.get("kingsoft_doc_urls", [])

    lines = [
        f"# {title}",
        "",
        f"**周报周期：** {period}  ",
        f"**汇报对象：** {subject or '未明确'}  ",
        f"**数据来源：** {source_names}  ",
    ]
    if configured_docs:
        lines.append(f"**配置文档：** {'、'.join(configured_docs)}")
    lines += ["", "## 一、数据来源概览", "", "| 数据来源 | 状态 | 说明 |", "| --- | --- | --- |"]
    for src in sources or [{"name": "用户提供内容", "status": "已提供", "note": "基于当前可用素材生成"}]:
        lines.append(md_table_row([src.get("name"), src.get("status"), src.get("note")]))

    lines += [
        "",
        "## 二、本周概览",
        "",
        f"- 总任务数：{stats['total']}",
        f"- 本周完成任务数：{stats['done']}",
        f"- 本周推进中任务数：{stats['progress']}",
        f"- 下周待跟进任务数：{stats['next']}",
        f"- 阻塞或延期任务数：{stats['blocked']}",
        "",
        text(data.get("overview"), "本周围绕重点任务持续推进，已完成事项形成明确产出，未完成事项已纳入后续跟进。"),
        "",
        "## 三、按项目汇总",
        "",
        "| 项目/医院客户 | 总任务 | 已完成 | 推进中 | 下周待跟进 | 阻塞/延期 | 本周重点 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in project_stats(tasks, report_project):
        row_stats = row["stats"]
        lines.append(md_table_row([row["project"], row_stats["total"], row_stats["done"], row_stats["progress"], row_stats["next"], row_stats["blocked"], row["summary"]]))

    lines += [
        "",
        "## 四、本周工作完成情况",
        "",
        "| 任务 | 状态 | 来源 | 本周进展 | 产出/结果 | 编号/链接 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for task in tasks:
        lines.append(md_table_row([task.get("name"), task.get("status"), task.get("source"), task.get("progress"), task.get("result"), link_ref(task)]))

    key_tasks = choose_key_tasks(tasks)
    lines += ["", "## 五、本周重点工作", ""]
    if key_tasks:
        for index, task in enumerate(key_tasks, 1):
            lines += [
                f"### {index}. {text(task.get('name'))}",
                "",
                f"- 重要性：{text(task.get('note'), '该事项对本周交付、协作或后续计划有直接影响。')}",
                f"- 本周进展：{text(task.get('progress'))}",
                f"- 关键产出：{text(task.get('result'), '暂无明确产出记录')}",
                f"- 当前状态：{text(task.get('status'))}",
                f"- 风险或依赖：{text(task.get('risk'), '暂无明显风险')}",
                f"- 下周动作：{text(task.get('next_plan'), '按当前进展继续跟进')}",
                "",
            ]
    else:
        lines.append("暂无可识别重点任务。")

    deliverables = [task for task in tasks if text(task.get("result"), "")]
    lines += ["", "## 六、本周成果与产出", ""]
    lines += [f"- {text(task.get('name'))}：{text(task.get('result'))}" for task in deliverables] or ["- 暂无明确成果记录。"]

    risks = [task for task in tasks if text(task.get("risk"), "")]
    lines += ["", "## 七、问题与风险", ""]
    lines += [f"- {text(task.get('name'))}：{text(task.get('risk'))}；建议动作：{text(task.get('next_plan'), '下周继续跟进确认')}" for task in risks] or ["暂无明显风险。"]

    next_plans = [task for task in tasks if text(task.get("next_plan"), "")]
    lines += ["", "## 八、下周计划", "", "### 高优先级计划", ""]
    high = [task for task in next_plans if "高" in text(task.get("priority"), "")]
    lines += [f"- {text(task.get('next_plan'))}（{text(task.get('name'))}）" for task in high] or ["- 暂无明确高优先级计划。"]
    lines += ["", "### 持续推进事项", ""]
    normal = [task for task in next_plans if task not in high and not text(task.get("risk"), "")]
    lines += [f"- {text(task.get('next_plan'))}（{text(task.get('name'))}）" for task in normal] or ["- 暂无明确持续推进事项。"]
    lines += ["", "### 风险跟进事项", ""]
    risk_next = [task for task in next_plans if text(task.get("risk"), "")]
    lines += [f"- {text(task.get('next_plan'))}（{text(task.get('name'))}）" for task in risk_next] or ["- 暂无明确风险跟进事项。"]

    lines += ["", "## 九、周总结", "", text(data.get("summary"), "本周工作整体按计划推进，重点事项已形成阶段性成果。下周将围绕未完成任务、风险跟进和关键交付继续推进，确保相关事项闭环。")]
    return "\n".join(lines) + "\n"


def badge_class(status):
    bucket = status_bucket(status)
    return {
        "done": "bg-green-100 text-green-700",
        "progress": "bg-blue-100 text-blue-700",
        "next": "bg-amber-100 text-amber-700",
        "blocked": "bg-red-100 text-red-700",
    }.get(bucket, "bg-gray-100 text-gray-700")


def render_html(data):
    tasks = data.get("tasks", [])
    sources = data.get("sources", []) or [{"name": "用户提供内容", "status": "已提供", "note": "基于当前可用素材生成"}]
    stats = build_stats(tasks)
    title = html.escape(text(data.get("title"), "工作周报"))
    period = html.escape(text(data.get("period"), "按可用数据推断的周报周期"))
    report_project = infer_report_project(data, tasks)
    meta = " / ".join(html.escape(v) for v in [report_project, text(data.get("team"), ""), text(data.get("person"), "")] if v)
    key_tasks = choose_key_tasks(tasks)
    risks = [task for task in tasks if text(task.get("risk"), "")]
    deliverables = [task for task in tasks if text(task.get("result"), "")]
    next_plans = [task for task in tasks if text(task.get("next_plan"), "")]
    configured_docs = data.get("tencent_doc_urls", []) + data.get("kingsoft_doc_urls", [])

    task_rows = "\n".join(
        f"""<tr class="border-t border-slate-200">
<td class="px-4 py-3 font-medium">{html.escape(text(t.get('name')))}</td>
<td class="px-4 py-3"><span class="rounded-full px-2 py-1 text-xs font-semibold {badge_class(t.get('status'))}">{html.escape(text(t.get('status')))}</span></td>
<td class="px-4 py-3 text-slate-600">{html.escape(text(t.get('source')))}</td>
<td class="px-4 py-3 text-slate-700">{html.escape(text(t.get('progress')))}</td>
<td class="px-4 py-3 text-slate-700">{html.escape(text(t.get('result'), '暂无明确产出记录'))}</td>
<td class="px-4 py-3">{html_ref(t)}</td>
</tr>"""
        for t in tasks
    )

    source_cards = "\n".join(
        f"""<div class="rounded-lg border border-slate-200 bg-white p-4">
<div class="font-semibold text-slate-900">{html.escape(text(s.get('name')))}</div>
<div class="mt-1 text-sm text-slate-500">{html.escape(text(s.get('status')))}</div>
<div class="mt-2 text-sm text-slate-600">{html.escape(text(s.get('note'), '无补充说明'))}</div>
</div>"""
        for s in sources
    )

    project_rows = "\n".join(
        f"""<tr class="border-t border-slate-200">
<td class="px-4 py-3 font-medium">{html.escape(row['project'])}</td>
<td class="px-4 py-3 text-right">{row['stats']['total']}</td>
<td class="px-4 py-3 text-right text-green-700">{row['stats']['done']}</td>
<td class="px-4 py-3 text-right text-blue-700">{row['stats']['progress']}</td>
<td class="px-4 py-3 text-right text-amber-700">{row['stats']['next']}</td>
<td class="px-4 py-3 text-right text-red-700">{row['stats']['blocked']}</td>
<td class="px-4 py-3 text-slate-700">{html.escape(row['summary'])}</td>
</tr>"""
        for row in project_stats(tasks, report_project)
    )

    key_cards = "\n".join(
        f"""<section class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
<div class="flex items-start justify-between gap-4">
<h3 class="text-lg font-semibold text-slate-900">{html.escape(text(t.get('name')))}</h3>
<span class="shrink-0 rounded-full px-2 py-1 text-xs font-semibold {badge_class(t.get('status'))}">{html.escape(text(t.get('status')))}</span>
</div>
<p class="mt-3 text-sm text-slate-600">重要性：{html.escape(text(t.get('note'), '该事项对本周交付、协作或后续计划有直接影响。'))}</p>
<p class="mt-2 text-sm text-slate-700">本周进展：{html.escape(text(t.get('progress')))}</p>
<p class="mt-2 text-sm text-slate-700">关键产出：{html.escape(text(t.get('result'), '暂无明确产出记录'))}</p>
<p class="mt-2 text-sm text-slate-700">风险或依赖：{html.escape(text(t.get('risk'), '暂无明显风险'))}</p>
<p class="mt-2 text-sm text-slate-700">下周动作：{html.escape(text(t.get('next_plan'), '按当前进展继续跟进'))}</p>
</section>"""
        for t in key_tasks
    ) or '<p class="text-slate-500">暂无可识别重点任务。</p>'

    deliverable_items = "\n".join(f"<li>{html.escape(text(t.get('name')))}：{html.escape(text(t.get('result')))}</li>" for t in deliverables) or "<li>暂无明确成果记录。</li>"
    risk_items = "\n".join(f"<li>{html.escape(text(t.get('name')))}：{html.escape(text(t.get('risk')))}；建议动作：{html.escape(text(t.get('next_plan'), '下周继续跟进确认'))}</li>" for t in risks) or "<li>暂无明显风险。</li>"
    next_items = "\n".join(f"<li>{html.escape(text(t.get('next_plan')))}（{html.escape(text(t.get('name')))}）</li>" for t in next_plans) or "<li>暂无明确下周计划。</li>"

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-50 text-slate-900">
  <main class="mx-auto max-w-6xl px-6 py-8">
    <header class="mb-8">
      <p class="text-sm font-medium text-slate-500">周报周期：{period}</p>
      <h1 class="mt-2 text-3xl font-bold tracking-tight">{title}</h1>
      <p class="mt-2 text-slate-600">{meta or '汇报对象未明确'}</p>
      <p class="mt-2 text-sm text-slate-500">{'配置文档：' + html.escape('、'.join(configured_docs)) if configured_docs else ''}</p>
    </header>

    <section class="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
      <div class="rounded-lg bg-white p-5 shadow-sm"><div class="text-sm text-slate-500">总任务数</div><div class="mt-2 text-3xl font-bold">{stats['total']}</div></div>
      <div class="rounded-lg bg-white p-5 shadow-sm"><div class="text-sm text-slate-500">本周完成</div><div class="mt-2 text-3xl font-bold text-green-600">{stats['done']}</div></div>
      <div class="rounded-lg bg-white p-5 shadow-sm"><div class="text-sm text-slate-500">推进中</div><div class="mt-2 text-3xl font-bold text-blue-600">{stats['progress']}</div></div>
      <div class="rounded-lg bg-white p-5 shadow-sm"><div class="text-sm text-slate-500">下周待跟进</div><div class="mt-2 text-3xl font-bold text-amber-600">{stats['next']}</div></div>
      <div class="rounded-lg bg-white p-5 shadow-sm"><div class="text-sm text-slate-500">阻塞延期</div><div class="mt-2 text-3xl font-bold text-red-600">{stats['blocked']}</div></div>
    </section>

    <section class="mb-8">
      <h2 class="mb-4 text-xl font-semibold">数据来源概览</h2>
      <div class="grid gap-4 md:grid-cols-2 lg:grid-cols-3">{source_cards}</div>
    </section>

    <section class="mb-8 rounded-lg bg-white p-5 shadow-sm">
      <h2 class="text-xl font-semibold">本周概览</h2>
      <p class="mt-3 text-slate-700">{html.escape(text(data.get('overview'), '本周围绕重点任务持续推进，已完成事项形成明确产出，未完成事项已纳入后续跟进。'))}</p>
    </section>

    <section class="mb-8">
      <h2 class="mb-4 text-xl font-semibold">按项目汇总</h2>
      <div class="overflow-x-auto rounded-lg bg-white shadow-sm">
        <table class="min-w-full text-left text-sm">
          <thead class="bg-slate-100 text-slate-600"><tr><th class="px-4 py-3">项目/医院客户</th><th class="px-4 py-3 text-right">总任务</th><th class="px-4 py-3 text-right">已完成</th><th class="px-4 py-3 text-right">推进中</th><th class="px-4 py-3 text-right">下周待跟进</th><th class="px-4 py-3 text-right">阻塞/延期</th><th class="px-4 py-3">本周重点</th></tr></thead>
          <tbody>{project_rows}</tbody>
        </table>
      </div>
    </section>

    <section class="mb-8">
      <h2 class="mb-4 text-xl font-semibold">本周工作完成情况</h2>
      <div class="overflow-x-auto rounded-lg bg-white shadow-sm">
        <table class="min-w-full text-left text-sm">
          <thead class="bg-slate-100 text-slate-600"><tr><th class="px-4 py-3">任务</th><th class="px-4 py-3">状态</th><th class="px-4 py-3">来源</th><th class="px-4 py-3">本周进展</th><th class="px-4 py-3">产出/结果</th><th class="px-4 py-3">编号/链接</th></tr></thead>
          <tbody>{task_rows}</tbody>
        </table>
      </div>
    </section>

    <section class="mb-8">
      <h2 class="mb-4 text-xl font-semibold">本周重点工作</h2>
      <div class="grid gap-4 md:grid-cols-2">{key_cards}</div>
    </section>

    <section class="mb-8 grid gap-4 lg:grid-cols-3">
      <div class="rounded-lg bg-white p-5 shadow-sm lg:col-span-1"><h2 class="text-xl font-semibold">成果与产出</h2><ul class="mt-3 list-disc space-y-2 pl-5 text-slate-700">{deliverable_items}</ul></div>
      <div class="rounded-lg bg-white p-5 shadow-sm lg:col-span-1"><h2 class="text-xl font-semibold">问题与风险</h2><ul class="mt-3 list-disc space-y-2 pl-5 text-slate-700">{risk_items}</ul></div>
      <div class="rounded-lg bg-white p-5 shadow-sm lg:col-span-1"><h2 class="text-xl font-semibold">下周计划</h2><ul class="mt-3 list-disc space-y-2 pl-5 text-slate-700">{next_items}</ul></div>
    </section>

    <section class="rounded-lg bg-slate-900 p-6 text-white">
      <h2 class="text-xl font-semibold">周总结</h2>
      <p class="mt-3 text-slate-100">{html.escape(text(data.get('summary'), '本周工作整体按计划推进，重点事项已形成阶段性成果。下周将围绕未完成任务、风险跟进和关键交付继续推进，确保相关事项闭环。'))}</p>
    </section>
  </main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Generate weekly report Markdown and HTML.")
    parser.add_argument("input_json", type=Path, nargs="?", help="Input JSON file (optional when using --fetch-sources)")
    parser.add_argument("--out-dir", type=Path, default=Path("."), help="Output directory")
    parser.add_argument("--config", type=Path, help="weekly-report-generator config JSON path")
    parser.add_argument("--fetch-sources", action="store_true", help="Auto-fetch data from configured sources")
    parser.add_argument("--start", help="Week start date (YYYY-MM-DD), default: this Monday")
    parser.add_argument("--end", help="Week end date (YYYY-MM-DD), default: this Sunday")
    parser.add_argument("--person", default="", help="Reporter name")
    parser.add_argument("--team", default="", help="Team name")
    parser.add_argument("--project", default="", help="Project name")
    args = parser.parse_args()

    # Determine config path
    config_path = args.config
    if not config_path:
        default_config = Path(__file__).resolve().parent.parent / "config" / "weekly-report-generator.json"
        if default_config.exists():
            config_path = default_config

    if args.fetch_sources:
        # Auto-fetch mode: use source_fetcher to get data from configured sources
        script_dir = Path(__file__).resolve().parent
        sys.path.insert(0, str(script_dir))
        from source_fetcher import generate_weekly_payload

        if not config_path or not config_path.exists():
            print("Error: --config is required for --fetch-sources mode", file=sys.stderr)
            sys.exit(1)

        config = json.loads(config_path.read_text(encoding="utf-8"))
        data = generate_weekly_payload(
            config, args.start, args.end, args.person, args.team, args.project
        )
    elif args.input_json:
        # JSON input mode
        data = json.loads(args.input_json.read_text(encoding="utf-8"))
        data = merge_config(data, config_path)
    else:
        print("Error: either provide input_json or use --fetch-sources", file=sys.stderr)
        sys.exit(1)

    tasks = data.get("tasks", [])

    # Build hierarchical output path: {reporter}_工作周报 / YYYY-MM /
    reporter_name = text(data.get("person"), "") or "未命名"
    reporter_folder = f"{reporter_name}_工作周报"

    period = text(data.get("period"), "")
    start_date, _ = parse_period_dates(period)
    if start_date and len(start_date) >= 6:
        month_folder = f"{start_date[:4]}-{start_date[4:6]}"
    else:
        month_folder = date.today().strftime("%Y-%m")

    hierarchical_dir = args.out_dir / reporter_folder / month_folder
    hierarchical_dir.mkdir(parents=True, exist_ok=True)

    # Generate filename based on person, project, and date range
    filename_base = generate_filename(data, tasks)
    md_path = hierarchical_dir / f"{filename_base}.md"
    html_path = hierarchical_dir / f"{filename_base}.html"

    md_path.write_text(render_markdown(data), encoding="utf-8")
    html_path.write_text(render_html(data), encoding="utf-8")

    print(f"Generated files:")
    print(f"  - {md_path}")
    print(f"  - {html_path}")


if __name__ == "__main__":
    main()
