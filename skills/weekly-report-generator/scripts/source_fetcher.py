#!/usr/bin/env python3
"""读取并归一化配置的数据源，生成周报任务数据。

核心能力：
- 读取腾讯文档/金山文档表格并按周范围筛选
- 智能识别表头字段含义并归一化为统一周任务模型
- 底稿状态分类、重点任务识别
- 只查询 skills 配置中指定的数据源
"""

from __future__ import annotations

import base64
import csv
import html as html_mod
import json
import random
import re
import subprocess
import zlib
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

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
TABLE_HEADERS_STANDARD = [
    "序号", "tfs需求号", "系统/模块", "问题描述", "影响度", "优先级别",
    "底稿类型", "底稿状态", "解决办法", "处理责任人", "提出科室",
    "提出人", "提出日期", "计划解决日期", "实际解决日期", "错误截图",
]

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
COMPLETED_STATUS_WORDS = ["已完成", "已关闭", "已解决", "完成", "关闭", "解决", "done", "closed", "resolved"]
IN_PROGRESS_WORDS = ["开发处理中", "处理中", "进行中", "开发中", "测试中", "验证中", "修复中", "推进中"]
PENDING_WORDS = ["待跟进", "待确认", "待处理", "待反馈", "待验收", "新建", "待定"]
BLOCKED_WORDS = ["阻塞", "卡住", "无法推进", "依赖", "挂起"]
DELAYED_WORDS = ["延期", "超期", "逾期", "推迟"]

STATUS_MAP = {
    "已完成": "completed", "已关闭": "completed", "已解决": "completed",
    "完成": "completed", "关闭": "completed",
    "开发处理中": "in_progress", "处理中": "in_progress", "进行中": "in_progress",
    "测试中": "in_progress", "验证中": "in_progress",
    "新建": "pending_followup", "待定": "pending_followup",
    "待处理": "pending_followup", "待确认": "pending_followup", "待反馈": "pending_followup",
    "挂起": "blocked", "延期": "delayed",
}

# 周报状态 → 展示标签
WEEKLY_STATUS_LABELS = {
    "completed": "已完成",
    "in_progress": "推进中",
    "pending_followup": "下周待跟进",
    "blocked": "阻塞/延期",
    "delayed": "阻塞/延期",
    "unknown": "未知",
}


# =============================================================================
# 重点任务识别规则
# =============================================================================
KEY_TASK_PRIORITY = {"A", "S", "a", "s", "高", "紧急", "urgent", "critical"}
KEY_TASK_IMPACT = {"高", "严重", "重大", "high", "critical", "major"}


# =============================================================================
# 字段别名映射
# =============================================================================
FIELD_ALIASES = {
    "title": ["title", "任务", "任务名称", "工作内容", "事项", "问题", "问题描述", "标题"],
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
    if value is None:
        return default
    return str(value).strip() or default


def _normalize_date(value: str) -> str:
    if not value:
        return ""
    value = value.strip().replace("\\", "-").replace("/", "-")
    match = re.search(r"(20\d{2}-\d{2}-\d{2})", value)
    return match.group(1) if match else value


def _classify_status(raw_status: str) -> str:
    if not raw_status:
        return "unknown"
    status_clean = raw_status.strip()
    for keyword, mapped in STATUS_MAP.items():
        if keyword in status_clean:
            return mapped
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
    if priority and priority.strip() in KEY_TASK_PRIORITY:
        return True
    if impact and impact.strip() in KEY_TASK_IMPACT:
        return True
    return False


def _build_header_index(headers: list[str]) -> dict[str, int]:
    index_map: dict[str, int] = {}
    for idx, header in enumerate(headers):
        header_clean = header.strip() if header else ""
        for std_field, aliases in HEADER_ALIASES.items():
            if std_field not in index_map and header_clean in aliases:
                index_map[std_field] = idx
                break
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
    lowered = {str(k).strip().lower(): v for k, v in row.items()}
    for alias in FIELD_ALIASES[field]:
        if alias in row and _text(row.get(alias)):
            return _text(row.get(alias))
        value = lowered.get(alias.lower())
        if _text(value):
            return _text(value)
    return ""


def _normalize_rows(rows: list[dict[str, Any]], source_name: str, source_url: str = "") -> list[dict[str, Any]]:
    """将原始行数据归一化为标准周任务格式"""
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
        actual_date = _normalize_date(_pick(row, "actual_date"))
        plan_date = _normalize_date(_pick(row, "plan_date"))

        task = {
            "source": source_name,
            "name": title,
            "description": _pick(row, "description"),
            "status": WEEKLY_STATUS_LABELS.get(status, "未知"),
            "status_raw": status,
            "owner": _pick(row, "owner"),
            "project": _pick(row, "project"),
            "priority": priority or "unknown",
            "impact": impact or "unknown",
            "due_date": plan_date,
            "actual_date": actual_date,
            "updated_at": _pick(row, "updated_at") or actual_date,
            "progress": _pick(row, "today_progress") or _pick(row, "description"),
            "result": _pick(row, "result"),
            "risk": _pick(row, "risk"),
            "next_plan": _pick(row, "next_step"),
            "ref": _pick(row, "ref"),
            "link": _pick(row, "url") or source_url,
            "is_key_task": _is_key_task(priority, impact, status),
        }
        tasks.append({key: value for key, value in task.items() if value != "" and value is not None})
    return tasks


def infer_project_name(*values: Any) -> str:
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


def _filter_by_week_range(tasks: list[dict[str, Any]], start_date: str, end_date: str) -> list[dict[str, Any]]:
    """按周范围筛选任务（实际解决日期或更新日期在周范围内）"""
    if not start_date or not end_date:
        return tasks
    filtered = []
    for task in tasks:
        actual = _text(task.get("actual_date"))
        updated = _text(task.get("updated_at"))
        dates_to_check = [actual, updated]
        for d in dates_to_check:
            if d and start_date <= d <= end_date:
                filtered.append(task)
                break
    return filtered


def _filter_all_tasks_for_week(tasks: list[dict[str, Any]], start_date: str, end_date: str) -> list[dict[str, Any]]:
    """周报：获取该周范围内所有任务（不限于当日完成），包括进行中和待跟进"""
    filtered = []
    for task in tasks:
        actual = _text(task.get("actual_date"))
        submit = _text(task.get("due_date"))
        updated = _text(task.get("updated_at"))
        # 只要有任一日期落在周范围内就纳入
        dates_to_check = [actual, submit, updated]
        included = False
        for d in dates_to_check:
            if d and start_date <= d <= end_date:
                included = True
                break
        if included:
            filtered.append(task)
    return filtered


def _apply_project(tasks: list[dict[str, Any]], project_name: str) -> list[dict[str, Any]]:
    if not project_name:
        return tasks
    for task in tasks:
        task.setdefault("project", project_name)
    return tasks


def _dedupe_tasks(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str, str, str]] = set()
    for task in tasks:
        key = (
            _text(task.get("name")),
            _text(task.get("actual_date")),
            _text(task.get("due_date")),
            _text(task.get("status")),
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
    for key in ["local_path", "export_path", "file"]:
        path_text = _text(config.get(key))
        if path_text:
            return _read_tabular_file(Path(path_text).expanduser(), source_name, source_url)
    return None


# =============================================================================
# HTTP 请求
# =============================================================================

def _http_get(url: str) -> str:
    if requests is None:
        raise RuntimeError("缺少 requests，无法直接读取在线文档页面。")
    response = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    response.encoding = response.encoding or "utf-8"
    return response.text


# =============================================================================
# 腾讯文档解析（复用日报的解析逻辑）
# =============================================================================

def _extract_tencent_doc_meta(html_text: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    match = re.search(r"basicClientVars=JSON\.parse\(decodeURIComponent\(escape\(atob\('([^']+)'\)\)\)\)", html_text)
    if match:
        decoded = base64.b64decode(match.group(1)).decode("utf-8", "ignore")
        data = json.loads(decoded)
        pad_info = data.get("docInfo", {}).get("padInfo", {})
        result["title"] = pad_info.get("padTitle")
        result["pad_id"] = pad_info.get("padId")
        result["pad_type"] = pad_info.get("padType")
    title = re.search(r"<title>(.*?)</title>", html_text, re.S)
    if title and not result.get("title"):
        result["title"] = html_mod.unescape(re.sub(r"<.*?>", "", title.group(1)).strip())
    return result


def _extract_jsonp_payload(text_value: str) -> dict[str, Any]:
    start = text_value.find("(")
    end = text_value.rfind(")")
    if start < 0 or end <= start:
        raise RuntimeError("腾讯文档 opendoc 未返回有效 JSONP。")
    return json.loads(text_value[start + 1:end])


def _decompress_b64_zlib(value: str) -> bytes:
    return zlib.decompress(base64.b64decode(value))


def _utf8_chunks(data: bytes) -> list[str]:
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
    match = re.search(r'id="opendoc-jsonp" src="([^"]+)"', html_text)
    if not match:
        raise RuntimeError("腾讯文档页面未找到 opendoc JSONP 地址。")
    url = html_mod.unescape(match.group(1))
    return "https:" + url if url.startswith("//") else url


def _fetch_tencent_opendoc(url: str, html_text: str) -> dict[str, Any]:
    if requests is None:
        raise RuntimeError("缺少 requests，无法读取腾讯文档 opendoc。")
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0", "Referer": url})
    session.get(url, timeout=20)
    response = session.get(_extract_tencent_opendoc_url(html_text), timeout=20)
    response.raise_for_status()
    return _extract_jsonp_payload(response.text)


def _extract_attributed_text_items(payload: dict[str, Any]) -> list[dict[str, Any]]:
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
    client_vars = opendoc.get("clientVars") or {}
    collab = client_vars.get("collab_client_vars") or {}
    for candidate in [collab.get("padSubId"), client_vars.get("padSubId")]:
        if _text(candidate):
            return _text(candidate)
    from urllib.parse import parse_qs, urlparse
    tab = parse_qs(urlparse(url).query).get("tab", [""])[0]
    return tab or "000001"


def _fetch_tencent_sheet_pages(
    url: str, opendoc: dict[str, Any], max_rows: int = 600, page_size: int = 60,
) -> list[dict[str, Any]]:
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
        "User-Agent": "Mozilla/5.0", "Referer": url,
        "Accept": "application/json, text/plain, */*",
    })
    try:
        session.get(url, timeout=20)
    except Exception:
        pass

    endpoint = "https://docs.qq.com/dop-api/get/sheet"
    payloads: list[dict[str, Any]] = []
    seen_signatures: set[str] = set()
    for startrow in range(0, max(1, max_rows), max(1, page_size)):
        params = {
            "tab": sub_id, "padId": global_pad_id, "subId": sub_id,
            "startrow": startrow, "endrow": max_row,
            "xsrf": "", "_r": f"{random.random():.16f}",
            "outformat": "1", "normal": "1", "nowb": "1", "preview_token": "",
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


def _is_date_chunk(value: str) -> bool:
    return bool(re.search(r"20\d{2}[/\\\-]\d{2}[/\\\-]\d{2}", value))


def _is_noise_chunk(value: str) -> bool:
    compact = value.strip()
    if not compact:
        return True
    if _is_date_chunk(compact):
        return False
    compact_clean = compact.strip("!#$%&'()*+-./0123456789:;<=>?@[\\]^_`{|}~ \t\r\n")
    if not compact_clean:
        return True
    if len(compact_clean) <= 1 and not any("一" <= char <= "鿿" for char in compact_clean):
        return True
    return compact_clean in NOISE_CHUNKS or compact_clean.startswith(("等线", "yyyy", "NOT(", "=\""))


def _clean_chunks(chunks: list[str]) -> list[str]:
    cleaned: list[str] = []
    for chunk in chunks:
        for part in chunk.splitlines():
            part = part.strip()
            part = re.sub(r"^[!#$%&'()*+\-./:;<=>?@[\\\]^_`{|}~]+", "", part)
            part = re.sub(r"^[A-Za-z](?=(?!级)[\u4e00-\u9fff])", "", part)
            if part and not _is_noise_chunk(part):
                cleaned.append(part)
    return cleaned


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


def _build_weekly_task_from_segment(
    segment: list[str], query_date: str, source_name: str, source_url: str, project_name: str,
) -> dict[str, Any] | None:
    """从文本片段构建周任务记录（周报适配版）"""
    values = [item for item in _clean_chunks(segment) if not _is_date_chunk(item)]
    if not values:
        return None

    status_idx, raw_status = _first_matching(values, _is_status_value)
    priority_idx, priority = _first_matching(values, _is_priority_value)
    impact_idx, impact = _first_matching(values, _is_impact_value)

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
    desc_end_candidates = [idx for idx in [impact_idx, priority_idx, status_idx] if idx > 0]
    desc_end = min(desc_end_candidates) if desc_end_candidates else min(len(values), 4)
    desc_start = 1 if len(values) > 1 else 0
    problem_parts = values[desc_start:desc_end]
    problem_desc = "；".join(part for part in problem_parts if part and part != module)
    if not problem_desc and len(values) > 1:
        problem_desc = values[1]

    if not module and not problem_desc:
        return None

    status = _classify_status(raw_status)
    weekly_status = WEEKLY_STATUS_LABELS.get(status, "未知")
    title = f"{module} - {problem_desc}" if module and problem_desc else (problem_desc or module)
    is_key = _is_key_task(priority, impact, status)

    return {
        "source": source_name,
        "name": title[:120],
        "description": f"影响度: {impact or '-'}; 优先级: {priority or '-'}; 底稿状态: {raw_status or '-'}",
        "status": weekly_status,
        "status_raw": status,
        "owner": owner,
        "project": project_name or module,
        "priority": priority or "unknown",
        "impact": impact or "unknown",
        "due_date": query_date,
        "actual_date": query_date if status == "completed" else "",
        "updated_at": query_date,
        "progress": problem_desc,
        "result": solution if status == "completed" else "",
        "risk": "" if status == "completed" else "需持续跟进",
        "next_plan": "继续跟进处理" if status != "completed" else "",
        "ref": "",
        "link": source_url,
        "is_key_task": is_key,
    }


def _extract_headers_from_chunks(chunks: list[str]) -> tuple[list[str], int]:
    for i, chunk in enumerate(chunks):
        if chunk.strip() == "序号":
            headers: list[str] = []
            current = i
            while current < len(chunks) and len(headers) < 16:
                c = chunks[current].strip()
                if c and not c.startswith(("等线", "yyyy", "NOT(", "=\"")):
                    if current > i and c.isdigit() and len(c) <= 3:
                        break
                    headers.append(c)
                current += 1
            if len(headers) >= 10:
                return headers, current
    return TABLE_HEADERS_STANDARD, 16


def _extract_tencent_tasks_week(
    chunks: list[str], source_name: str, source_url: str, start_date: str, end_date: str,
    project_name: str, reporter_name: str = "",
) -> list[dict[str, Any]]:
    """从腾讯文档文本片段中提取周范围内的任务数据"""
    if not chunks:
        return []

    headers, data_start = _extract_headers_from_chunks(chunks)
    date_pattern = re.compile(r"(20\d{2}[/\\\-]\d{2}[/\\\-]\d{2})")

    date_entries = []
    for i in range(data_start, len(chunks)):
        chunk = chunks[i]
        date_match = date_pattern.search(chunk)
        if date_match:
            date_entries.append({"index": i, "date_raw": date_match.group(0), "chunk": chunk})

    if not date_entries:
        return _extract_tencent_tasks_simple_week(chunks, source_name, source_url, start_date, end_date, project_name)

    tasks: list[dict[str, Any]] = []
    for entry_idx, entry in enumerate(date_entries):
        query_date = _normalize_date(entry["date_raw"])
        # 周范围筛选
        if not (start_date <= query_date <= end_date):
            continue
        idx = entry["index"]
        prev_boundary = date_entries[entry_idx - 1]["index"] + 1 if entry_idx > 0 else data_start
        segment = chunks[prev_boundary:idx + 1]
        task = _build_weekly_task_from_segment(segment, query_date, source_name, source_url, project_name)
        if task:
            tasks.append({key: value for key, value in task.items() if value != "" and value is not None})

    return tasks


def _extract_tencent_tasks_simple_week(
    chunks: list[str], source_name: str, source_url: str,
    start_date: str, end_date: str, project_name: str,
) -> list[dict[str, Any]]:
    """简化版周范围任务提取（回退方案）"""
    tasks: list[dict[str, Any]] = []
    cleaned = _clean_chunks(chunks)
    date_pattern = re.compile(r"(20\d{2}[/\\\-]\d{2}[/\\\-]\d{2})")

    for i, chunk in enumerate(cleaned):
        date_match = date_pattern.search(chunk)
        if not date_match:
            continue
        query_date = _normalize_date(date_match.group(0))
        if not (start_date <= query_date <= end_date):
            continue

        body = "\n".join(cleaned[max(0, i - 3):i + 3])
        status = "completed" if any(w in body for w in COMPLETED_STATUS_WORDS) else "in_progress"
        weekly_status = WEEKLY_STATUS_LABELS.get(status, "未知")

        tasks.append({
            "source": source_name,
            "name": f"{project_name or '工作记录'} {query_date}",
            "description": body[:500],
            "status": weekly_status,
            "status_raw": status,
            "project": project_name,
            "due_date": query_date,
            "actual_date": query_date if status == "completed" else "",
            "updated_at": query_date,
            "progress": body[:300],
            "result": "已从文档中解析" if status == "completed" else "",
            "risk": "",
            "next_plan": "继续跟进" if status != "completed" else "",
            "ref": "",
            "link": source_url,
            "is_key_task": False,
        })

    return tasks


# =============================================================================
# 数据源获取主函数
# =============================================================================

def _fetch_tencent(
    config: dict[str, Any], start_date: str, end_date: str, reporter_name: str = "",
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """获取腾讯文档数据源（周范围）"""
    name = _text(config.get("name"), "腾讯文档")
    url = _text(config.get("url"))

    # 优先读取本地导出文件
    local_tasks = _read_configured_file(config, name, url)
    if local_tasks is not None:
        week_tasks = _filter_by_week_range(local_tasks, start_date, end_date)
        return week_tasks, {"name": name, "status": "已读取", "note": f"读取本地导出文件，周范围匹配 {len(week_tasks)} 条记录"}

    if not url:
        return [], {"name": name, "status": "未配置", "note": "缺少腾讯文档地址"}

    try:
        html_text = _http_get(url)
        meta = _extract_tencent_doc_meta(html_text)
        title = _text(meta.get("title"), url)
        opendoc = _fetch_tencent_opendoc(url, html_text)

        # 提取项目名称
        collab = ((opendoc.get("clientVars") or {}).get("collab_client_vars") or {})
        sheet_names = []
        for header in collab.get("header") or []:
            for item in header.get("d", []) if isinstance(header, dict) else []:
                if isinstance(item, dict) and item.get("name"):
                    sheet_names.append(_text(item.get("name")))
        project_name = infer_project_name(
            config.get("project"), config.get("hospital"), config.get("customer"),
            title, " ".join(sheet_names)
        )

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
            tasks.extend(_extract_tencent_tasks_week(
                chunks, name, url, start_date, end_date, project_name, reporter_name
            ))

        tasks = _dedupe_tasks(tasks)
        tasks = _apply_project(tasks, project_name)

        week_count = len(tasks)
        note_parts = [f"文档: {title}"]
        if meta.get("pad_id"):
            note_parts.append(f"pad_id={meta['pad_id']}")
        if tasks:
            note_parts.append(f"周范围 {start_date} ~ {end_date} 匹配 {week_count} 条")
            note_parts.append(f"解析分页块 {parsed_pages} 个")
        else:
            note_parts.append(f"周范围内无匹配记录")

        return tasks, {"name": name, "status": "已读取", "note": "；".join(note_parts)}

    except Exception as exc:
        return [], {"name": name, "status": "读取失败", "note": str(exc)}


def _fetch_kingsoft(
    config: dict[str, Any], start_date: str, end_date: str,
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """获取金山文档数据源（周范围）"""
    name = _text(config.get("name"), "金山文档")
    url = _text(config.get("url"))

    local_tasks = _read_configured_file(config, name, url)
    if local_tasks is not None:
        week_tasks = _filter_by_week_range(local_tasks, start_date, end_date)
        return week_tasks, {"name": name, "status": "已读取", "note": f"读取本地导出文件 {len(week_tasks)} 条记录"}

    file_id = _text(config.get("file_id"))
    sheet_id = config.get("sheet_id")
    if not file_id or sheet_id in (None, ""):
        return [], {"name": name, "status": "未读取", "note": "缺少 file_id 或 sheet_id"}

    try:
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
            check=True, capture_output=True, text=True, timeout=30,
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
        week_tasks = _filter_by_week_range(tasks, start_date, end_date)
        return week_tasks, {"name": name, "status": "已读取", "note": f"kdocs-cli 读取，周范围匹配 {len(week_tasks)} 条记录"}
    except Exception as exc:
        return [], {"name": name, "status": "读取失败", "note": f"kdocs-cli 失败: {exc}"}


def fetch_configured_sources(
    config: dict[str, Any],
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, Any]:
    """获取所有已配置数据源的周任务数据

    Args:
        config: 配置字典
        start_date: 周开始日期 (YYYY-MM-DD)，默认本周一
        end_date: 周结束日期 (YYYY-MM-DD)，默认本周日

    Returns:
        {"tasks": [...], "sources": [...], "reporter": "...", "start_date": "...", "end_date": "..."}
    """
    today = date.today()
    if not start_date:
        # 默认本周一
        start_date = (today - timedelta(days=today.weekday())).isoformat()
    if not end_date:
        # 默认本周日
        end_date = (today + timedelta(days=6 - today.weekday())).isoformat()

    reporter_name = ""
    reporter_config = config.get("reporter", {})
    if isinstance(reporter_config, dict):
        reporter_name = _text(reporter_config.get("name"))

    tasks: list[dict[str, Any]] = []
    sources: list[dict[str, str]] = []

    # 腾讯文档（主要数据源）
    tencent_config = config.get("tencent_docs")
    if isinstance(tencent_config, dict) and tencent_config.get("enabled"):
        tencent_tasks, tencent_source = _fetch_tencent(tencent_config, start_date, end_date, reporter_name)
        tasks.extend(tencent_tasks)
        sources.append(tencent_source)

    # 金山文档
    kingsoft_config = config.get("kingsoft_docs")
    if isinstance(kingsoft_config, dict) and kingsoft_config.get("enabled"):
        kingsoft_tasks, kingsoft_source = _fetch_kingsoft(kingsoft_config, start_date, end_date)
        tasks.extend(kingsoft_tasks)
        sources.append(kingsoft_source)

    return {
        "tasks": tasks,
        "sources": sources,
        "reporter": reporter_name,
        "start_date": start_date,
        "end_date": end_date,
    }


# =============================================================================
# 生成周报所需的 JSON 输入数据
# =============================================================================

def generate_weekly_payload(
    config: dict[str, Any],
    start_date: str | None = None,
    end_date: str | None = None,
    person: str = "",
    team: str = "",
    project: str = "",
) -> dict[str, Any]:
    """生成周报 JSON 输入数据（可直接传给 generate_weekly_report.py）

    将获取的原始任务数据转换为周报生成器所需的格式。
    """
    source_data = fetch_configured_sources(config, start_date, end_date)
    tasks = source_data["tasks"]
    sources = source_data["sources"]
    reporter = person or source_data["reporter"] or "丁立建"
    sd = source_data["start_date"]
    ed = source_data["end_date"]

    # 构建周报 overview
    stats = {"total": len(tasks), "done": 0, "progress": 0, "next": 0, "blocked": 0}
    for t in tasks:
        s = _text(t.get("status_raw"), "unknown")
        if s == "completed":
            stats["done"] += 1
        elif s == "in_progress":
            stats["progress"] += 1
        elif s == "pending_followup":
            stats["next"] += 1
        elif s in ("blocked", "delayed"):
            stats["blocked"] += 1

    # 推断项目名
    if not project:
        projects = set()
        for t in tasks:
            p = _text(t.get("project"))
            if p:
                projects.add(p)
        if len(projects) == 1:
            project = projects.pop()
        elif projects:
            project = "多项目工作周报"

    overview = f"本周围绕重点任务持续推进，共处理 {stats['total']} 项任务，已完成 {stats['done']} 项，推进中 {stats['progress']} 项。"
    if stats["blocked"]:
        overview += f" 存在 {stats['blocked']} 项阻塞/延期任务需关注。"

    summary = "本周工作整体按计划推进，重点事项已形成阶段性成果。下周将围绕未完成任务、风险跟进和关键交付继续推进，确保相关事项闭环。"

    # 构建周任务的进度/结果字段
    enhanced_tasks = []
    for t in tasks:
        enhanced = dict(t)
        # 确保有 progress 字段（周报展示用）
        if not _text(enhanced.get("progress")):
            enhanced["progress"] = _text(enhanced.get("description"))
        # 已完成任务的 result
        if enhanced.get("status_raw") == "completed" and not _text(enhanced.get("result")):
            enhanced["result"] = "已完成处理"
        # 去重字段
        if "status_raw" in enhanced:
            del enhanced["status_raw"]
        enhanced_tasks.append(enhanced)

    return {
        "title": "实施周报",
        "period": f"{sd} 至 {ed}",
        "person": reporter,
        "team": team,
        "project": project,
        "tencent_doc_urls": [config.get("tencent_docs", {}).get("url", "")] if config.get("tencent_docs", {}).get("enabled") else [],
        "kingsoft_doc_urls": [config.get("kingsoft_docs", {}).get("url", "")] if config.get("kingsoft_docs", {}).get("enabled") else [],
        "mcp_sources": [],
        "sources": sources,
        "tasks": enhanced_tasks,
        "overview": overview,
        "summary": summary,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="从配置数据源获取周报任务数据。")
    parser.add_argument("config", type=Path, help="配置文件路径")
    parser.add_argument("--start", help="周开始日期 (YYYY-MM-DD)，默认本周一")
    parser.add_argument("--end", help="周结束日期 (YYYY-MM-DD)，默认本周日")
    parser.add_argument("--person", default="", help="汇报人")
    parser.add_argument("--team", default="", help="团队")
    parser.add_argument("--project", default="", help="项目名称")
    parser.add_argument("--out", type=Path, help="输出 JSON 文件路径")
    args = parser.parse_args()

    config = json.loads(args.config.read_text(encoding="utf-8"))
    payload = generate_weekly_payload(
        config, args.start, args.end, args.person, args.team, args.project
    )
    output = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output + "\n", encoding="utf-8")
        print(f"Generated: {args.out}")
    else:
        print(output)


if __name__ == "__main__":
    main()
