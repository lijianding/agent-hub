#!/usr/bin/env python3
"""读取并归一化配置的数据源，生成日报任务数据。

核心能力：
- 读取腾讯文档表格的表头信息并理解字段含义
- 默认按"实际解决日期"字段查询当日数据
- 底稿状态为"已完成"或"已关闭"的任务归类为已完成
- 根据"计划解决日期"生成明日计划
- 重点任务识别：优先级别为 A 或 S，或影响度为"高"
- 只查询 skills 配置中指定的数据源
"""

from __future__ import annotations

import base64
import csv
import html
import json
import random
import re
import subprocess
import zlib
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

try:
    import pandas as pd
except Exception:
    pd = None

try:
    import requests
except Exception:
    requests = None


# =============================================================================
# 腾讯文档表格表头定义（工作底稿标准字段）
# =============================================================================
# 这些字段来自腾讯文档工作底稿表格的表头行，通过 opendoc 解析获得
TABLE_HEADERS_STANDARD = [
    "序号",           # 0
    "tfs需求号",      # 1
    "系统/模块",      # 2
    "问题描述",       # 3
    "影响度",         # 4
    "优先级别",       # 5
    "底稿类型",       # 6
    "底稿状态",       # 7
    "解决办法",       # 8
    "处理责任人",     # 9
    "提出科室",       # 10
    "提出人",         # 11
    "提出日期",       # 12
    "计划解决日期",   # 13
    "实际解决日期",   # 14
    "错误截图",       # 15
]

# 表头字段别名映射（用于匹配不同表格的表头变体）
HEADER_ALIASES = {
    "序号": ["序号", "编号", "#"],
    "tfs需求号": ["tfs需求号", "TFS需求号", "TFS ID", "需求号", "需求编号"],
    "系统/模块": ["系统/模块", "系统模块", "模块", "系统", "所属系统"],
    "问题描述": ["问题描述", "描述", "任务描述", "工作内容", "事项", "问题"],
    "影响度": ["影响度", "影响程度", "严重程度", "影响范围"],
    "优先级别": ["优先级别", "优先级", "优先度", "紧急程度", "级别"],
    "底稿类型": ["底稿类型", "类型", "问题类型", "任务类型"],
    "底稿状态": ["底稿状态", "状态", "处理状态", "任务状态", "进度"],
    "解决办法": ["解决办法", "解决方案", "处理方式", "解决方法", "处理结果"],
    "处理责任人": ["处理责任人", "责任人", "负责人", "处理人", "经办人", "owner"],
    "提出科室": ["提出科室", "科室", "来源科室", "提出部门"],
    "提出人": ["提出人", "提交人", "创建人", "报告人"],
    "提出日期": ["提出日期", "提交日期", "创建日期", "日期", "提出时间"],
    "计划解决日期": ["计划解决日期", "计划完成日期", "预计解决日期", "计划日期", "到期日期"],
    "实际解决日期": ["实际解决日期", "完成日期", "解决日期", "关闭日期", "实际完成日期"],
    "错误截图": ["错误截图", "截图", "附件"],
}


# =============================================================================
# 状态映射规则
# =============================================================================
# 已完成 = 底稿状态为"已完成"或"已关闭"
COMPLETED_STATUS_WORDS = ["已完成", "已关闭", "已解决", "完成", "关闭", "解决", "done", "closed", "resolved"]

STATUS_MAP = {
    "已完成": "completed",
    "已关闭": "completed",
    "已解决": "completed",
    "完成": "completed",
    "关闭": "completed",
    "开发处理中": "in_progress",
    "处理中": "in_progress",
    "进行中": "in_progress",
    "测试中": "in_progress",
    "验证中": "in_progress",
    "新建": "pending_followup",
    "待定": "pending_followup",
    "待处理": "pending_followup",
    "待确认": "pending_followup",
    "待反馈": "pending_followup",
    "挂起": "blocked",
    "延期": "delayed",
}

# 进行中的状态关键词
IN_PROGRESS_WORDS = ["开发处理中", "处理中", "进行中", "开发中", "测试中", "验证中", "修复中", "推进中"]

# 待跟进的状态关键词
PENDING_WORDS = ["待跟进", "待确认", "待处理", "待反馈", "待验收", "新建", "待定"]

# 阻塞/延期关键词
BLOCKED_WORDS = ["阻塞", "卡住", "无法推进", "依赖", "挂起"]
DELAYED_WORDS = ["延期", "超期", "逾期", "推迟"]


# =============================================================================
# 重点任务识别规则
# =============================================================================
# 重点任务条件（满足任一即可）：
# 1. 优先级别为 A 或 S
# 2. 影响度为"高"
KEY_TASK_PRIORITY = {"A", "S", "a", "s", "高", "紧急", "urgent", "critical"}
KEY_TASK_IMPACT = {"高", "严重", "重大", "high", "critical", "major"}


# =============================================================================
# 字段别名映射（用于 CSV/JSON 等非腾讯文档格式）
# =============================================================================
FIELD_ALIASES = {
    "title": ["title", "任务", "任务名称", "工作内容", "事项", "问题", "问题描述", "标题", "事件标题"],
    "description": ["description", "描述", "任务描述", "详细描述", "备注"],
    "status": ["status", "状态", "处理状态", "进度", "底稿状态"],
    "owner": ["owner", "负责人", "处理人", "责任人", "经办人", "处理责任人"],
    "project": ["project", "项目", "所属项目", "医院", "客户", "系统/模块"],
    "priority": ["priority", "优先级", "紧急程度", "优先级别"],
    "impact": ["impact", "影响度", "影响程度", "严重程度"],
    "plan_date": ["plan_date", "计划解决日期", "计划完成日期", "预计完成日期", "到期日期"],
    "submit_date": ["submit_date", "提出日期", "提交日期", "创建日期"],
    "actual_date": ["actual_date", "实际解决日期", "完成日期", "解决日期", "关闭日期", "实际完成日期"],
    "updated_at": ["updated_at", "更新时间", "更新日期", "修改时间", "处理时间", "日期"],
    "today_progress": ["today_progress", "今日进展", "处理过程", "进展说明", "当天进展"],
    "result": ["result", "结果", "处理结果", "产出", "完成情况", "解决办法"],
    "risk": ["risk", "风险", "问题风险", "阻塞原因", "延期原因"],
    "next_step": ["next_step", "下一步", "明日计划", "后续计划", "待跟进事项"],
    "ref": ["ref", "编号", "tfs需求号", "TFS需求号", "ID", "id", "事件单号", "工单号", "TFS ID"],
    "url": ["url", "链接", "地址"],
}


PROJECT_SUFFIX_RE = re.compile(r"(问题底稿|工作底稿|日报|周报|项目|实施|上线|问题清单)$")
NOISE_CHUNKS = {
    "序号", "tfs需求号", "系统/模块", "问题描述", "影响度", "优先级别", "底稿类型", "底稿状态",
    "解决办法", "处理责任人", "提出科室", "提出人", "提出日期", "计划解决日期", "实际解决日期",
    "错误截图", "变更计划日期", "(变更后日期)", "变更后日期)", "变更后日期",
}


def _text(value: Any, default: str = "") -> str:
    """安全地将值转换为字符串"""
    if value is None:
        return default
    return str(value).strip() or default


def _normalize_date(value: str) -> str:
    """标准化日期格式：2026\05\12 或 2026/05/12 -> 2026-05-12"""
    if not value:
        return ""
    value = value.strip().replace("\\", "-").replace("/", "-")
    match = re.search(r"(20\d{2}-\d{2}-\d{2})", value)
    return match.group(1) if match else value


def _classify_status(raw_status: str) -> str:
    """分类任务状态"""
    if not raw_status:
        return "unknown"

    status_clean = raw_status.strip()

    # 先精确匹配
    for keyword, mapped in STATUS_MAP.items():
        if keyword in status_clean:
            return mapped

    # 模糊匹配
    status_lower = status_clean.lower()
    for word in COMPLETED_STATUS_WORDS:
        if word.lower() in status_lower:
            return "completed"
    for word in IN_PROGRESS_WORDS:
        if word.lower() in status_lower:
            return "in_progress"
    for word in PENDING_WORDS:
        if word.lower() in status_lower:
            return "pending_followup"
    for word in BLOCKED_WORDS:
        if word.lower() in status_lower:
            return "blocked"
    for word in DELAYED_WORDS:
        if word.lower() in status_lower:
            return "delayed"

    return "unknown"


def _is_key_task(priority: str, impact: str, status: str) -> bool:
    """判断是否为重点任务

    重点任务条件（满足任一）：
    - 优先级别为 A 或 S
    - 影响度为"高"
    """
    # 优先级 A 或 S
    if priority and priority.strip() in KEY_TASK_PRIORITY:
        return True

    # 影响度为高
    if impact and impact.strip() in KEY_TASK_IMPACT:
        return True

    return False


def _build_header_index(headers: list[str]) -> dict[str, int]:
    """根据实际读取的表头构建字段索引映射

    将表头中的列名映射到标准字段名和列索引。
    返回 {标准字段名: 列索引} 的字典。
    """
    index_map: dict[str, int] = {}

    # 第一轮：精确匹配，避免"实际解决日期"被"日期"这类泛化别名误归为提出日期。
    for idx, header in enumerate(headers):
        header_clean = header.strip() if header else ""
        for std_field, aliases in HEADER_ALIASES.items():
            if std_field not in index_map and header_clean in aliases:
                index_map[std_field] = idx
                break

    # 第二轮：保守模糊匹配，只使用长度较长的别名，且不覆盖精确匹配结果。
    for idx, header in enumerate(headers):
        header_clean = header.strip() if header else ""
        for std_field, aliases in HEADER_ALIASES.items():
            if std_field in index_map:
                break
            for alias in aliases:
                if len(alias) >= 3 and (alias in header_clean or header_clean in alias):
                    index_map[std_field] = idx
                    break

    return index_map


def _pick(row: dict[str, Any], field: str) -> str:
    """从行数据中按字段别名提取值"""
    lowered = {str(k).strip().lower(): v for k, v in row.items()}
    for alias in FIELD_ALIASES[field]:
        if alias in row and _text(row.get(alias)):
            return _text(row.get(alias))
        value = lowered.get(alias.lower())
        if _text(value):
            return _text(value)
    return ""


def _normalize_rows(rows: list[dict[str, Any]], source_name: str, source_url: str = "") -> list[dict[str, Any]]:
    """将原始行数据归一化为标准任务格式"""
    tasks: list[dict[str, Any]] = []
    for row in rows:
        title = _pick(row, "title")
        if not title:
            non_empty = [_text(value) for value in row.values() if _text(value)]
            title = non_empty[0] if non_empty else ""
        if not title:
            continue

        raw_status = _pick(row, "status")
        status = _classify_status(raw_status)

        priority = _pick(row, "priority")
        impact = _pick(row, "impact")
        plan_date = _normalize_date(_pick(row, "plan_date"))
        submit_date = _normalize_date(_pick(row, "submit_date"))
        actual_date = _normalize_date(_pick(row, "actual_date"))

        task = {
            "source": source_name,
            "title": title,
            "description": _pick(row, "description"),
            "status": status,
            "owner": _pick(row, "owner"),
            "project": _pick(row, "project"),
            "priority": priority or "unknown",
            "impact": impact or "unknown",
            "submit_date": submit_date,
            "actual_date": actual_date,
            "plan_date": plan_date,
            "updated_at": _pick(row, "updated_at") or actual_date or submit_date,
            "today_progress": _pick(row, "today_progress") or _pick(row, "description"),
            "result": _pick(row, "result"),
            "risk": _pick(row, "risk"),
            "next_step": _pick(row, "next_step"),
            "ref": _pick(row, "ref"),
            "url": _pick(row, "url") or source_url,
            "is_key_task": _is_key_task(priority, impact, status),
        }

        # 清理空值
        tasks.append({key: value for key, value in task.items() if value != "" and value is not None})

    return tasks


def infer_project_name(*values: Any) -> str:
    """从多个候选值中推断项目名称"""
    for value in values:
        raw = _text(value)
        if not raw:
            continue
        for part in re.split(r"[/|,，;；\n\r\t]+", raw):
            candidate = part.strip()
            if not candidate:
                continue
            if any(word in candidate for word in ["医院", "卫生院", "妇幼", "中医", "人民医院", "客户"]):
                return PROJECT_SUFFIX_RE.sub("", candidate).strip(" -_：:")
        candidate = PROJECT_SUFFIX_RE.sub("", raw).strip(" -_：:")
        if candidate and len(candidate) <= 40 and not candidate.startswith(("http://", "https://")):
            return candidate
    return ""


def _canonical_date_field(value: str) -> str:
    """将配置中的日期字段名归一化为任务字段名。"""
    raw = _text(value, "actual_date")
    mapping = {
        "实际解决日期": "actual_date",
        "实际完成日期": "actual_date",
        "完成日期": "actual_date",
        "解决日期": "actual_date",
        "关闭日期": "actual_date",
        "actual_date": "actual_date",
        "提出日期": "submit_date",
        "提交日期": "submit_date",
        "创建日期": "submit_date",
        "submit_date": "submit_date",
        "计划解决日期": "plan_date",
        "计划完成日期": "plan_date",
        "plan_date": "plan_date",
    }
    return mapping.get(raw, raw)


def _filter_by_date(tasks: list[dict[str, Any]], report_date: str, date_field: str = "actual_date") -> list[dict[str, Any]]:
    """按报告日期筛选任务，默认按实际解决日期匹配。"""
    if not report_date:
        return tasks
    field = _canonical_date_field(date_field)
    return [task for task in tasks if _text(task.get(field)) == report_date]


def _filter_tomorrow_plan_candidates(tasks: list[dict[str, Any]], report_date: str) -> list[dict[str, Any]]:
    """筛选用于明日计划的未完成任务。"""
    from datetime import datetime, timedelta

    try:
        tomorrow = (datetime.strptime(report_date, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    except ValueError:
        tomorrow = ""
    candidates = []
    for task in tasks:
        if task.get("status") == "completed":
            continue
        if tomorrow and _text(task.get("plan_date")) == tomorrow:
            candidates.append(task)
    return candidates


def _generate_tomorrow_plan(tasks: list[dict[str, Any]], report_date: str) -> list[dict[str, Any]]:
    """根据计划解决日期生成明日计划

    规则：
    - 已完成/已关闭的任务不列入计划
    - 按计划解决日期（plan_date）升序排列
    - 优先展示计划日期在明天的任务
    """
    from datetime import datetime, timedelta

    plan_items: list[dict[str, Any]] = []

    # 计算明天的日期
    try:
        target_date = datetime.strptime(report_date, "%Y-%m-%d")
        tomorrow = (target_date + timedelta(days=1)).strftime("%Y-%m-%d")
    except ValueError:
        tomorrow = ""

    for task in tasks:
        status = task.get("status", "unknown")

        # 已完成或已关闭的任务不列入计划
        if status == "completed":
            continue

        plan_date = _text(task.get("plan_date"))
        title = _text(task.get("title"), "未命名任务")
        next_step = _text(task.get("next_step"))
        owner = _text(task.get("owner"))

        # 构建计划项
        plan_item = {
            "title": title,
            "status": status,
            "owner": owner,
            "source": _text(task.get("source")),
            "ref": _text(task.get("ref")),
        }

        if plan_date:
            plan_item["plan_date"] = plan_date
            # 判断是否为明日计划
            is_tomorrow = (plan_date == tomorrow)
            plan_item["is_tomorrow"] = is_tomorrow

            if not next_step:
                plan_item["next_step"] = f"计划于 {plan_date} 完成"
            else:
                plan_item["next_step"] = next_step
        else:
            plan_item["plan_date"] = "未设定期限"
            plan_item["is_tomorrow"] = False
            plan_item["next_step"] = next_step or "继续推进"

        plan_items.append(plan_item)

    # 排序：明日计划的排前面，然后按计划日期升序
    def sort_key(item: dict) -> tuple:
        # 明日计划优先
        is_tomorrow = 0 if item.get("is_tomorrow") else 1
        plan_date = item.get("plan_date", "9999-99-99")
        return (is_tomorrow, plan_date)

    plan_items.sort(key=sort_key)
    return plan_items


def _apply_project(tasks: list[dict[str, Any]], project_name: str) -> list[dict[str, Any]]:
    """为任务列表设置默认项目名称"""
    if not project_name:
        return tasks
    for task in tasks:
        task.setdefault("project", project_name)
    return tasks


def _dedupe_tasks(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """按核心字段去重，避免 opendoc 与分页块重叠造成重复任务。"""
    result: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str, str, str]] = set()
    for task in tasks:
        key = (
            _text(task.get("title")),
            _text(task.get("actual_date")),
            _text(task.get("submit_date")),
            _text(task.get("draft_status")),
            _text(task.get("project")),
        )
        if key in seen:
            continue
        seen.add(key)
        result.append(task)
    return result


# =============================================================================
# 文件读取
# =============================================================================

def _read_tabular_file(path: Path, source_name: str, source_url: str = "") -> list[dict[str, Any]]:
    """读取本地表格文件（JSON/CSV/Excel/Markdown）"""
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            rows = data.get("tasks") or data.get("rows") or data.get("data") or []
            if data.get("tasks"):
                return [task for task in rows if isinstance(task, dict)]
        else:
            rows = data
        return _normalize_rows([row for row in rows if isinstance(row, dict)], source_name, source_url)
    if suffix in {".csv", ".tsv"}:
        delimiter = "\t" if suffix == ".tsv" else ","
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            return _normalize_rows(list(csv.DictReader(f, delimiter=delimiter)), source_name, source_url)
    if suffix in {".xlsx", ".xls"}:
        if pd is None:
            raise RuntimeError("读取 Excel 需要 pandas/openpyxl。")
        frame = pd.read_excel(path)
        return _normalize_rows(frame.fillna("").to_dict("records"), source_name, source_url)
    if suffix in {".md", ".txt"}:
        rows = [{"工作内容": line.strip()} for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        return _normalize_rows(rows, source_name, source_url)
    raise RuntimeError(f"暂不支持的本地文件类型: {path.suffix}")


def _read_configured_file(config: dict[str, Any], source_name: str, source_url: str) -> list[dict[str, Any]] | None:
    """读取配置中指定的本地导出文件"""
    for key in ["local_path", "export_path", "file"]:
        path_text = _text(config.get(key))
        if path_text:
            return _read_tabular_file(Path(path_text).expanduser(), source_name, source_url)
    return None


# =============================================================================
# HTTP 请求
# =============================================================================

def _http_get(url: str) -> str:
    """HTTP GET 请求"""
    if requests is None:
        raise RuntimeError("缺少 requests，无法直接读取在线文档页面。")
    response = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    response.encoding = response.encoding or "utf-8"
    return response.text


# =============================================================================
# 腾讯文档解析
# =============================================================================

def _extract_tencent_doc_meta(html_text: str) -> dict[str, Any]:
    """从腾讯文档页面提取元信息"""
    result: dict[str, Any] = {}
    match = re.search(r"basicClientVars=JSON\.parse\(decodeURIComponent\(escape\(atob\('([^']+)'\)\)\)\)", html_text)
    if match:
        decoded = base64.b64decode(match.group(1)).decode("utf-8", "ignore")
        data = json.loads(decoded)
        pad_info = data.get("docInfo", {}).get("padInfo", {})
        result["title"] = pad_info.get("padTitle")
        result["pad_id"] = pad_info.get("padId")
        result["pad_type"] = pad_info.get("padType")
        result["can_export"] = data.get("authInfo", {}).get("attribute", {}).get("canExport")
    title = re.search(r"<title>(.*?)</title>", html_text, re.S)
    if title and not result.get("title"):
        result["title"] = unquote(re.sub(r"<.*?>", "", title.group(1)).strip())
    return result


def _extract_jsonp_payload(text_value: str) -> dict[str, Any]:
    """解析 JSONP 数据"""
    start = text_value.find("(")
    end = text_value.rfind(")")
    if start < 0 or end <= start:
        raise RuntimeError("腾讯文档 opendoc 未返回有效 JSONP。")
    return json.loads(text_value[start + 1:end])


def _decompress_b64_zlib(value: str) -> bytes:
    """Base64 + zlib 解压缩"""
    return zlib.decompress(base64.b64decode(value))


def _utf8_chunks(data: bytes) -> list[str]:
    """从二进制数据中提取 UTF-8 文本片段"""
    pattern = re.compile(rb'(?:[\x09\x0a\x0d\x20-\x7e]|[\xe4-\xe9][\x80-\xbf]{2}){1,}')
    chunks: list[str] = []
    for match in pattern.finditer(data):
        try:
            value = match.group().decode("utf-8").strip("\x00 \t\r\n")
        except UnicodeDecodeError:
            continue
        if value and (any("一" <= char <= "鿿" for char in value) or _is_date_chunk(value)):
            chunks.append(value)
    return chunks


def _extract_tencent_opendoc_url(html_text: str) -> str:
    """从腾讯文档页面提取 opendoc JSONP 地址"""
    match = re.search(r'id="opendoc-jsonp" src="([^"]+)"', html_text)
    if not match:
        raise RuntimeError("腾讯文档页面未找到 opendoc JSONP 地址。")
    url = html.unescape(match.group(1))
    return "https:" + url if url.startswith("//") else url


def _fetch_tencent_opendoc(url: str, html_text: str) -> dict[str, Any]:
    """获取腾讯文档 opendoc 数据"""
    if requests is None:
        raise RuntimeError("缺少 requests，无法读取腾讯文档 opendoc。")
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0", "Referer": url})
    session.get(url, timeout=20)
    response = session.get(_extract_tencent_opendoc_url(html_text), timeout=20)
    response.raise_for_status()
    return _extract_jsonp_payload(response.text)


def _extract_attributed_text_items(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """兼容 opendoc 与 dop-api/get/sheet 的 initialAttributedText 结构。"""
    text_items: Any = []
    client_vars = payload.get("clientVars") or {}
    collab = client_vars.get("collab_client_vars") or {}
    if collab:
        text_items = ((collab.get("initialAttributedText") or {}).get("text") or [])
    if not text_items:
        text_items = (((payload.get("data") or {}).get("initialAttributedText") or {}).get("text") or [])
    if not text_items:
        text_items = ((payload.get("initialAttributedText") or {}).get("text") or [])
    return [item for item in text_items if isinstance(item, dict)]


def _extract_tencent_text_chunks(payload: dict[str, Any]) -> list[str]:
    """从 opendoc/get-sheet 数据中提取所有文本片段"""
    text_items = _extract_attributed_text_items(payload)
    chunks: list[str] = []
    for item in text_items:
        for key in ["workbook", "related_sheet"]:
            value = item.get(key)
            if isinstance(value, str):
                try:
                    chunks.extend(_utf8_chunks(_decompress_b64_zlib(value)))
                except Exception:
                    continue
        for block in item.get("block_datas") or []:
            if isinstance(block, dict) and isinstance(block.get("related_sheet"), str):
                try:
                    chunks.extend(_utf8_chunks(_decompress_b64_zlib(block["related_sheet"])))
                except Exception:
                    continue
    return chunks


def _extract_tencent_sub_id(url: str, opendoc: dict[str, Any]) -> str:
    """提取当前 sheet 页 subId，优先使用文档运行态，其次使用 URL tab。"""
    client_vars = opendoc.get("clientVars") or {}
    collab = client_vars.get("collab_client_vars") or {}
    for candidate in [collab.get("padSubId"), client_vars.get("padSubId")]:
        if _text(candidate):
            return _text(candidate)
    tab = parse_qs(urlparse(url).query).get("tab", [""])[0]
    return tab or "000001"


def _fetch_tencent_sheet_pages(
    url: str,
    opendoc: dict[str, Any],
    max_rows: int = 600,
    page_size: int = 60,
) -> list[dict[str, Any]]:
    """使用腾讯文档前端 sheet 分页接口补齐 opendoc 只返回首屏的问题。

    公开可访问的表格页面会在 opendoc 中暴露 globalPadId。前端随后通过
    /dop-api/get/sheet 按 startrow 分页拉取表格块；短 padId 会返回
    ProPadMeta is empty，因此这里必须使用 globalPadId。
    """
    if requests is None:
        return []
    client_vars = opendoc.get("clientVars") or {}
    collab = client_vars.get("collab_client_vars") or {}
    global_pad_id = _text(client_vars.get("globalPadId"))
    if not global_pad_id:
        return []

    sub_id = _extract_tencent_sub_id(url, opendoc)
    max_row = int(collab.get("maxRow") or max_rows)
    rev = _text(collab.get("rev"))
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0",
        "Referer": url,
        "Accept": "application/json, text/plain, */*",
    })
    try:
        session.get(url, timeout=20)
    except Exception:
        pass

    endpoint = "https://docs.qq.com/dop-api/get/sheet"
    payloads: list[dict[str, Any]] = []
    seen_signatures: set[str] = set()
    start_rows = list(range(0, max(1, max_rows), max(1, page_size)))
    for startrow in start_rows:
        params = {
            "tab": sub_id,
            "padId": global_pad_id,
            "subId": sub_id,
            "startrow": startrow,
            "endrow": max_row,
            "xsrf": "",
            "_r": f"{random.random():.16f}",
            "outformat": "1",
            "normal": "1",
            "nowb": "1",
            "preview_token": "",
        }
        if rev:
            params["rev"] = rev
        try:
            response = session.get(endpoint, params=params, timeout=20)
            response.raise_for_status()
            data = response.json()
        except Exception:
            continue
        if data.get("retcode") not in (0, "0"):
            continue
        chunks = _extract_tencent_text_chunks(data)
        signature = "|".join(chunks[:20])
        if signature and signature in seen_signatures:
            continue
        if signature:
            seen_signatures.add(signature)
        payloads.append(data)
    return payloads


def _is_noise_chunk(value: str) -> bool:
    """判断文本片段是否为噪音数据"""
    compact = value.strip()
    if not compact:
        return True
    if _is_date_chunk(compact):
        return False
    compact = compact.strip("!#$%&'()*+-./0123456789:;<=>?@[\\]^_`{|}~ \t\r\n")
    if not compact:
        return True
    if len(compact) <= 1 and not any("一" <= char <= "鿿" for char in compact):
        return True
    return compact in NOISE_CHUNKS or compact.startswith(("等线", "yyyy", "NOT(", "=\""))


def _clean_chunks(chunks: list[str]) -> list[str]:
    """清理文本片段列表，去除噪音"""
    cleaned: list[str] = []
    for chunk in chunks:
        for part in chunk.splitlines():
            part = part.strip()
            part = re.sub(r"^[!#$%&'()*+\-./:;<=>?@[\\\]^_`{|}~]+", "", part)
            part = re.sub(r"^[A-Za-z](?=(?!级)[\u4e00-\u9fff])", "", part)
            if part and not _is_noise_chunk(part):
                cleaned.append(part)
    return cleaned


def _is_date_chunk(value: str) -> bool:
    return bool(re.search(r"20\d{2}[/\\\-]\d{2}[/\\\-]\d{2}", value))


def _is_status_value(value: str) -> bool:
    return any(word in value for word in COMPLETED_STATUS_WORDS + IN_PROGRESS_WORDS + PENDING_WORDS + BLOCKED_WORDS + DELAYED_WORDS)


def _is_priority_value(value: str) -> bool:
    raw = value.strip().upper().replace("级", "")
    return raw in {"S", "A", "B", "C", "D"} or value.strip() in {"S级", "A级", "B级", "C级", "D级"}


def _is_impact_value(value: str) -> bool:
    return value.strip() in {"高", "中", "低"}


def _is_type_value(value: str) -> bool:
    return any(word in value for word in ["BUG", "需求", "单据", "报表", "流程", "接口", "配置"])


def _looks_like_owner(value: str) -> bool:
    return bool(re.fullmatch(r"[\u4e00-\u9fff]{2,4}", value)) and value not in {"高", "中", "低"}


def _looks_like_department(value: str) -> bool:
    return any(word in value for word in ["科", "室", "站", "中心", "病区"])


def _first_matching(values: list[str], predicate: Any) -> tuple[int, str]:
    for idx, value in enumerate(values):
        if predicate(value):
            return idx, value
    return -1, ""


def _build_task_from_segment(
    segment: list[str],
    query_date: str,
    date_field: str,
    source_name: str,
    source_url: str,
    project_name: str,
) -> dict[str, Any] | None:
    values = [item for item in _clean_chunks(segment) if not _is_date_chunk(item)]
    if not values:
        return None

    status_idx, raw_status = _first_matching(values, _is_status_value)
    priority_idx, priority = _first_matching(values, _is_priority_value)
    impact_idx, impact = _first_matching(values, _is_impact_value)

    # Heuristics around the standard header order:
    # 系统/模块, 问题描述..., 影响度, 优先级别, 底稿类型, 底稿状态, 解决办法, 处理责任人, 提出科室, 提出人, 提出日期
    type_idx = -1
    draft_type = ""
    search_start = (priority_idx + 1) if priority_idx >= 0 else 0
    for idx in range(search_start, len(values)):
        if _is_type_value(values[idx]) and idx != status_idx:
            type_idx, draft_type = idx, values[idx]
            break

    solution = ""
    owner = ""
    department = ""
    if status_idx >= 0:
        for idx in range(status_idx + 1, len(values)):
            if not solution and not _looks_like_owner(values[idx]) and not _looks_like_department(values[idx]):
                solution = values[idx]
                continue
            if not owner and _looks_like_owner(values[idx]):
                owner = values[idx]
                continue
            if not department and _looks_like_department(values[idx]):
                department = values[idx]

    if not department:
        _, department = _first_matching(values[status_idx + 1 if status_idx >= 0 else 0:], _looks_like_department)
    if not owner:
        _, owner = _first_matching(values[status_idx + 1 if status_idx >= 0 else 0:], _looks_like_owner)

    module = values[0] if values else ""
    desc_end_candidates = [idx for idx in [impact_idx, priority_idx, type_idx, status_idx] if idx > 0]
    desc_end = min(desc_end_candidates) if desc_end_candidates else min(len(values), 4)
    desc_start = 1 if len(values) > 1 else 0
    problem_parts = values[desc_start:desc_end]
    problem_desc = "；".join(part for part in problem_parts if part and part != module)
    if not problem_desc and len(values) > 1:
        problem_desc = values[1]

    if not module and not problem_desc:
        return None

    status = _classify_status(raw_status)
    title = f"{module} - {problem_desc}" if module and problem_desc else (problem_desc or module)
    is_key = _is_key_task(priority, impact, status)

    next_step = "" if status == "completed" else "继续跟进处理"
    result = solution if status == "completed" else ""
    return {
        "source": source_name,
        "title": title[:120],
        "description": f"影响度: {impact or '-'}; 优先级: {priority or '-'}; 底稿类型: {draft_type or '-'}; 底稿状态: {raw_status or '-'}",
        "status": status,
        "owner": owner,
        "project": project_name or module,
        "priority": priority or "unknown",
        "impact": impact or "unknown",
        "draft_type": draft_type,
        "draft_status": raw_status,
        "department": department,
        "submit_date": query_date if date_field == "submit_date" else "",
        "actual_date": query_date if date_field == "actual_date" else "",
        "updated_at": query_date,
        "today_progress": problem_desc,
        "result": result,
        "next_step": next_step,
        "ref": "",
        "url": source_url,
        "is_key_task": is_key,
    }


def _extract_headers_from_chunks(chunks: list[str]) -> tuple[list[str], int]:
    """从文本片段中提取表头信息

    遍历 chunks 找到"序号"开头的位置，读取连续的 16 个字段作为表头。

    返回:
        (headers, data_start_index) - 表头列表和数据起始索引
    """
    for i, chunk in enumerate(chunks):
        if chunk.strip() == "序号":
            # 从当前位置开始连续收集表头
            headers: list[str] = []
            current = i
            while current < len(chunks) and len(headers) < 16:
                c = chunks[current].strip()
                # 判断是否是有效的表头名称（包含中文或标准字段名）
                if c and not c.startswith(("等线", "yyyy", "NOT(", "=\"")):
                    # 检查是否已经进入数据区（纯数字序号）
                    if current > i and c.isdigit() and len(c) <= 3:
                        break
                    headers.append(c)
                current += 1

            # 如果收集到足够的表头（接近 16 个），认为找到了
            if len(headers) >= 10:
                return headers, current

    # 返回默认表头
    return TABLE_HEADERS_STANDARD, 16


def _extract_tasks_from_table_chunks(
    chunks: list[str],
    source_name: str,
    source_url: str,
    report_date: str,
    project_name: str,
    reporter_name: str = "",
    date_field: str = "actual_date",
) -> list[dict[str, Any]]:
    """从表格结构的文本片段中解析任务数据

    核心流程：
    1. 先识别表头，确定字段与列索引的映射关系
    2. 找到日期定位点，按记录提取数据
    3. 将各列数据按表头映射填充到任务字段中
    """
    if not chunks:
        return []

    # 第一步：提取表头
    headers, data_start = _extract_headers_from_chunks(chunks)

    # 第二步：构建表头索引映射
    header_index = _build_header_index(headers)

    # 第三步：找到所有日期定位点。腾讯文档 opendoc 压缩块不直接暴露单元格坐标，
    # 这里根据配置的日期字段（默认实际解决日期）作为记录锚点。
    date_pattern = re.compile(r"(20\d{2}[/\\\-]\d{2}[/\\\-]\d{2})")

    date_entries = []
    for i in range(data_start, len(chunks)):
        chunk = chunks[i]
        date_match = date_pattern.search(chunk)
        if date_match:
            date_entries.append({
                "index": i,
                "date_raw": date_match.group(0),
                "chunk": chunk,
            })

    if not date_entries:
        return _extract_tasks_simple(chunks, source_name, source_url, report_date, project_name, header_index, headers, date_field)

    # 第四步：逐条解析记录，只保留查询日期的数据。
    tasks: list[dict[str, Any]] = []
    for entry_idx, entry in enumerate(date_entries):
        query_date = _normalize_date(entry["date_raw"])
        if query_date != report_date:
            continue
        idx = entry["index"]
        prev_boundary = date_entries[entry_idx - 1]["index"] + 1 if entry_idx > 0 else data_start
        segment = chunks[prev_boundary:idx + 1]
        task = _build_task_from_segment(segment, query_date, date_field, source_name, source_url, project_name)
        if task:
            tasks.append({key: value for key, value in task.items() if value != "" and value is not None})

    return tasks


def _extract_tasks_simple(
    chunks: list[str],
    source_name: str,
    source_url: str,
    report_date: str,
    project_name: str,
    header_index: dict[str, int],
    headers: list[str],
    date_field: str = "actual_date",
) -> list[dict[str, Any]]:
    """简化的任务提取（当无法按日期定位时使用）"""
    tasks: list[dict[str, Any]] = []
    cleaned = _clean_chunks(chunks)

    # 尝试找日期
    date_pattern = re.compile(r"(20\d{2}[/\\\-]\d{2}[/\\\-]\d{2})")
    date_chunks = [(i, c) for i, c in enumerate(cleaned) if date_pattern.search(c)]

    if not date_chunks:
        return tasks

    for i, chunk in date_chunks:
        date_match = date_pattern.search(chunk)
        if not date_match:
            continue
        query_date = _normalize_date(date_match.group(0))
        if query_date != report_date:
            continue

        body = "\n".join(cleaned[max(0, i - 3):i + 3])
        status = "completed" if any(w in body for w in COMPLETED_STATUS_WORDS) else "in_progress"

        tasks.append({
            "source": source_name,
            "title": f"{project_name or '工作记录'} {query_date}",
            "description": body[:500],
            "status": status,
            "project": project_name,
            "submit_date": query_date if date_field == "submit_date" else "",
            "actual_date": query_date if date_field == "actual_date" else "",
            "updated_at": query_date,
            "today_progress": body[:300],
            "result": "已从文档中解析" if status == "completed" else "",
            "next_step": "继续跟进" if status != "completed" else "",
            "ref": "",
            "url": source_url,
            "is_key_task": False,
        })

    return tasks


def _extract_tencent_tasks_structured(
    chunks: list[str],
    source_name: str,
    source_url: str,
    report_date: str,
    project_name: str,
    reporter_name: str = "",
    date_field: str = "actual_date",
) -> list[dict[str, Any]]:
    """结构化解析腾讯文档任务数据（主入口）

    先尝试按表格结构解析，失败后回退到简化解析。
    """
    if not chunks:
        return []

    # 尝试表格结构解析
    tasks = _extract_tasks_from_table_chunks(
        chunks, source_name, source_url, report_date, project_name, reporter_name, date_field
    )

    return tasks


# =============================================================================
# 数据源获取主函数
# =============================================================================

def _fetch_tencent(config: dict[str, Any], report_date: str, reporter_name: str = "") -> tuple[list[dict[str, Any]], dict[str, str]]:
    """获取腾讯文档数据源

    只读取配置中指定的腾讯文档，不查询其他数据源。
    """
    name = _text(config.get("name"), "腾讯文档")
    url = _text(config.get("url"))
    date_field = _canonical_date_field(_text(config.get("date_field"), "actual_date"))

    # 优先读取本地导出文件
    local_tasks = _read_configured_file(config, name, url)
    if local_tasks is not None:
        today_tasks = _filter_by_date(local_tasks, report_date, date_field)
        return today_tasks, {"name": name, "status": "已读取", "note": f"读取本地导出文件 {len(today_tasks)} 条记录"}

    if not url:
        return [], {"name": name, "status": "未配置", "note": "缺少腾讯文档地址"}

    try:
        html_text = _http_get(url)
        meta = _extract_tencent_doc_meta(html_text)
        title = _text(meta.get("title"), url)
        opendoc = _fetch_tencent_opendoc(url, html_text)

        # 提取项目名称
        collab = ((opendoc.get("clientVars") or {}).get("collab_client_vars") or {})
        headers_meta = collab.get("header") or []
        sheet_names = []
        for header in headers_meta:
            for item in header.get("d", []) if isinstance(header, dict) else []:
                if isinstance(item, dict) and item.get("name"):
                    sheet_names.append(_text(item.get("name")))
        project_name = infer_project_name(
            config.get("project"), config.get("hospital"), config.get("customer"),
            title, " ".join(sheet_names)
        )

        # 提取文本片段并结构化解析。opendoc 只包含初始块，继续使用
        # dop-api/get/sheet 按 startrow 分页补齐后续行。
        max_rows = int(config.get("max_rows") or 600)
        page_size = int(config.get("page_size") or 60)
        payloads = [opendoc] + _fetch_tencent_sheet_pages(url, opendoc, max_rows=max_rows, page_size=page_size)

        tasks: list[dict[str, Any]] = []
        parsed_pages = 0
        for payload in payloads:
            chunks = _extract_tencent_text_chunks(payload)
            if not chunks:
                continue
            parsed_pages += 1
            tasks.extend(_extract_tencent_tasks_structured(
                chunks, name, url, report_date, project_name, reporter_name, date_field
            ))
        tasks = _dedupe_tasks(tasks)
        tasks = _apply_project(tasks, project_name)

        # 解析器默认已按配置日期字段筛选当日任务；这里再做一次保护。
        today_tasks = [t for t in tasks if t.get(date_field) == report_date]
        all_count = len(tasks)
        today_count = len(today_tasks)

        note_parts = [f"文档: {title}"]
        if meta.get("pad_id"):
            note_parts.append(f"pad_id={meta['pad_id']}")

        if today_tasks:
            note_parts.append(f"按 {date_field}={report_date} 读取 {today_count} 条")
            note_parts.append(f"解析分页块 {parsed_pages} 个")
        elif tasks:
            note_parts.append(f"无当日 ({report_date}) 记录，未返回非查询日期数据")
        else:
            note_parts.append("未能解析到任务记录")

        return today_tasks, {"name": name, "status": "已读取", "note": "；".join(note_parts)}

    except Exception as exc:
        return [], {"name": name, "status": "读取失败", "note": str(exc)}


def _fetch_kingsoft(config: dict[str, Any], report_date: str) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """获取金山文档数据源"""
    name = _text(config.get("name"), "金山文档")
    url = _text(config.get("url"))
    date_field = _canonical_date_field(_text(config.get("date_field"), "actual_date"))

    local_tasks = _read_configured_file(config, name, url)
    if local_tasks is not None:
        today_tasks = _filter_by_date(local_tasks, report_date, date_field)
        return today_tasks, {"name": name, "status": "已读取", "note": f"读取本地导出文件 {len(today_tasks)} 条记录"}

    file_id = _text(config.get("file_id"))
    sheet_id = config.get("sheet_id")
    if not file_id or sheet_id in (None, ""):
        return [], {"name": name, "status": "未读取", "note": "缺少 file_id 或 sheet_id"}

    try:
        from urllib.parse import urlparse

        def _a1_to_range(value: str) -> dict[str, int]:
            match = re.match(r"^([A-Z]+)(\d+):([A-Z]+)(\d+)$", value.strip().upper())
            if not match:
                return {"rowFrom": 0, "rowTo": 100, "colFrom": 0, "colTo": 15}

            def col_to_index(col: str) -> int:
                n = 0
                for char in col:
                    n = n * 26 + (ord(char) - ord("A") + 1)
                return n - 1

            c1, r1, c2, r2 = match.groups()
            return {"rowFrom": int(r1) - 1, "rowTo": int(r2) - 1, "colFrom": col_to_index(c1), "colTo": col_to_index(c2)}

        args = {"file_id": file_id, "sheetId": int(sheet_id), "range": _a1_to_range(_text(config.get("range"), "A1:P101"))}
        proc = subprocess.run(
            ["kdocs-cli", "sheet", "get-range-data", "--output", "json", "--args", json.dumps(args, ensure_ascii=False)],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        data = json.loads(proc.stdout)
        values = data.get("values") or data.get("data", {}).get("values") or data.get("rangeData") or []
        if not values:
            return [], {"name": name, "status": "无数据", "note": "kdocs-cli 返回空数据"}

        headers = [str(cell).strip() for cell in values[0]]
        rows = []
        for raw in values[1:]:
            if isinstance(raw, list):
                rows.append({headers[idx] if idx < len(headers) and headers[idx] else f"列{idx + 1}": raw[idx] for idx in range(len(raw))})

        tasks = _normalize_rows(rows, name, url)
        today_tasks = _filter_by_date(tasks, report_date, date_field)
        return today_tasks, {"name": name, "status": "已读取", "note": f"kdocs-cli 读取 {len(today_tasks)} 条记录"}
    except Exception as exc:
        return [], {"name": name, "status": "读取失败", "note": f"kdocs-cli 失败: {exc}"}


def _fetch_ticket_mcp(config: dict[str, Any], report_date: str) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """获取事件单 MCP 数据源"""
    name = _text(config.get("name"), "事件单 MCP")
    query = config.get("query") if isinstance(config.get("query"), dict) else {}
    date_field = _canonical_date_field(_text(query.get("date_field"), "actual_date"))
    local_tasks = _read_configured_file(config, name, "")
    if local_tasks is not None:
        today_tasks = _filter_by_date(local_tasks, report_date, date_field)
        return today_tasks, {"name": name, "status": "已读取", "note": "读取本地导出文件"}

    server = _text(config.get("server"))
    tool = _text(config.get("tool"))
    if not server or not tool:
        return [], {"name": name, "status": "未配置", "note": "缺少 MCP server/tool 配置"}
    return [], {"name": name, "status": "待 MCP 调用", "note": f"{server} / {tool}；需通过 Agent 调用 MCP 后归一化"}


def _iter_source_configs(config: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """读取单个或多个数据源配置，兼容旧版 dict 与新版 list。"""
    value = config.get(key)
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    if isinstance(value, dict):
        return [value]
    return []


def fetch_configured_sources(config: dict[str, Any], report_date: str | None = None) -> dict[str, Any]:
    """获取所有已配置数据源的任务数据

    只查询 skills 配置中启用的数据源（tencent_docs、kingsoft_docs、ticket_mcp），
    不查询其他来源信息。

    Args:
        config: 配置字典
        report_date: 报告日期，默认今天

    Returns:
        {"tasks": [...], "sources": [...], "reporter": "...", "report_date": "..."}
    """
    report_date = report_date or date.today().isoformat()

    # 获取汇报人配置
    reporter_name = ""
    reporter_config = config.get("reporter", {})
    if isinstance(reporter_config, dict):
        reporter_name = _text(reporter_config.get("name"))

    tasks: list[dict[str, Any]] = []
    sources: list[dict[str, str]] = []

    # 只查询配置中启用的数据源，不区分主要/备用。
    for tencent_config in _iter_source_configs(config, "tencent_docs"):
        if not tencent_config.get("enabled"):
            continue
        tencent_tasks, tencent_source = _fetch_tencent(tencent_config, report_date, reporter_name)
        tasks.extend(tencent_tasks)
        sources.append(tencent_source)

    for kingsoft_config in _iter_source_configs(config, "kingsoft_docs"):
        if not kingsoft_config.get("enabled"):
            continue
        kingsoft_tasks, kingsoft_source = _fetch_kingsoft(kingsoft_config, report_date)
        tasks.extend(kingsoft_tasks)
        sources.append(kingsoft_source)

    # 事件单 MCP（按需通过 Agent 调用）
    ticket_config = config.get("ticket_mcp")
    if isinstance(ticket_config, dict) and ticket_config.get("enabled"):
        ticket_tasks, ticket_source = _fetch_ticket_mcp(ticket_config, report_date)
        tasks.extend(ticket_tasks)
        sources.append(ticket_source)

    return {
        "tasks": tasks,
        "sources": sources,
        "reporter": reporter_name,
        "report_date": report_date,
    }


def main() -> None:
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="配置文件路径")
    parser.add_argument("--date", default=date.today().isoformat(), help="报告日期 (YYYY-MM-DD)")
    parser.add_argument("--out", type=Path, help="可选输出 JSON 文件路径")
    args = parser.parse_args()

    payload = fetch_configured_sources(json.loads(args.config.read_text(encoding="utf-8")), args.date)
    output = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
