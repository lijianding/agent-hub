"""
Field inference and record construction for implementation work papers.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from difflib import SequenceMatcher
from typing import Any, Dict, Iterable, List, Optional

from schema import (
    DATE_INPUT_FORMAT,
    DRAFT_TYPE_KEYWORDS,
    FALLBACK_DROP_DOWN_VALUES,
    IMPACT_KEYWORDS,
    MODULE_KEYWORDS,
    URGENCY_KEYWORDS,
    URGENCY_OVERRIDE_KEYWORDS,
    WorkbookSpec,
    normalize_field_name,
)


def _allowed(field: str, spec: Optional[WorkbookSpec] = None) -> List[str]:
    if spec:
        values = spec.valid_values(field)
        if values:
            return values
    return FALLBACK_DROP_DOWN_VALUES.get(field, [])


def normalize_date(value: Any) -> str:
    """把常见写法的日期统一成 `YYYY-MM-DD`，识别不了原样返回（空值返回空）。

    支持：2026年9月3日、2026.08.04、2026/8/4、2026-8-4、20260804、date/datetime 对象，
    以及带时分秒的写法（如 `2026-09-03 10:30:00`，截取日期部分）。
    """
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.strftime(DATE_INPUT_FORMAT)
    if isinstance(value, date):
        return value.strftime(DATE_INPUT_FORMAT)

    text = str(value).strip()
    if not text:
        return ""

    patterns = (
        r"^(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日?$",
        r"^(\d{4})[.\-/年]\s*(\d{1,2})\s*[.\-/月]\s*(\d{1,2})\s*日?$",
        r"^(\d{4})(\d{2})(\d{2})$",
        # 带时分秒（末尾不锚定）：只取日期部分，时间信息对底稿无意义。
        r"^(\d{4})[.\-/年]\s*(\d{1,2})\s*[.\-/月]\s*(\d{1,2})",
    )
    for pattern in patterns:
        m = re.match(pattern, text)
        if m:
            return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return text


def infer_module(text: str, spec: Optional[WorkbookSpec] = None, history_records: Optional[List[Dict[str, Any]]] = None) -> str:
    valid_modules = _allowed("系统/模块", spec)
    text = text or ""

    # Exact mention wins.
    for module in valid_modules:
        if module and module != "系统/模块" and module in text:
            return module

    # Domain keywords.
    best_module = ""
    best_score = 0
    for module, keywords in MODULE_KEYWORDS.items():
        if module not in valid_modules:
            continue
        score = sum(1 for kw in keywords if kw and kw in text)
        if score > best_score:
            best_score = score
            best_module = module
    if best_module:
        return best_module

    # Historical similarity.
    if history_records:
        candidate = _similar_history_value(text, history_records, "系统/模块", valid_modules)
        if candidate:
            return candidate

    return ""


def infer_draft_type(text: str, spec: Optional[WorkbookSpec] = None, history_records: Optional[List[Dict[str, Any]]] = None) -> str:
    valid_types = _allowed("底稿类型", spec)
    text = text or ""

    for keywords, draft_type in DRAFT_TYPE_KEYWORDS:
        if draft_type not in valid_types:
            continue
        if any(kw in text for kw in keywords):
            # A request containing "新增/增加" should remain a new demand even if it
            # also mentions reports or statistics.
            if draft_type == "报表单据类" and any(kw in text for kw in ("新增", "增加", "添加", "支持")):
                continue
            return draft_type

    if history_records:
        candidate = _similar_history_value(text, history_records, "底稿类型", valid_types)
        if candidate:
            return candidate

    return "其他" if "其他" in valid_types else (valid_types[0] if valid_types else "")


def infer_impact(text: str, spec: Optional[WorkbookSpec] = None) -> str:
    valid = _allowed("影响度", spec)
    for impact, keywords in IMPACT_KEYWORDS.items():
        if impact in valid and any(kw in text for kw in keywords):
            return impact
    return "中" if "中" in valid else (valid[0] if valid else "")


def infer_urgency(text: str, spec: Optional[WorkbookSpec] = None) -> str:
    valid = _allowed("紧急度", spec)
    result = ""
    for urgency, keywords in URGENCY_KEYWORDS.items():
        if urgency in valid and any(kw in text for kw in keywords):
            result = urgency
            break
    if not result:
        result = "紧急" if "紧急" in valid else (valid[0] if valid else "")

    # 资金/医保/合规链路不降级：措辞里带"报表""统计"等排期信号也不算一般
    if result == "一般" and "紧急" in valid:
        if any(kw in (text or "") for kw in URGENCY_OVERRIDE_KEYWORDS):
            result = "紧急"
    return result


def infer_priority(impact: str, urgency: str, spec: Optional[WorkbookSpec] = None,
                   draft_type: str = "") -> str:
    """影响度+紧急度推导优先级，系统功能异常会额外抬升。

    规则：
      - 高 + 危急              -> A级
      - 高 或 危急              -> B级
      - 紧急(=非危急) + 系统BUG类  -> B级（系统实时功能坏了，优先处理；等同高/危急处理）
      - 低 + 一般              -> D级
      - 其余                   -> C级
    """
    valid = _allowed("优先级别", spec)
    if impact == "高" and urgency == "危急" and "A级" in valid:
        return "A级"
    if (impact == "高" or urgency == "危急") and "B级" in valid:
        return "B级"
    if urgency == "紧急" and draft_type == "系统BUG类" and "B级" in valid:
        return "B级"
    if impact == "低" and urgency == "一般" and "D级" in valid:
        return "D级"
    return "C级" if "C级" in valid else (valid[0] if valid else "")


def coerce_dropdown_value(field: str, value: Any, spec: Optional[WorkbookSpec] = None) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if not text:
        return ""
    valid = _allowed(field, spec)
    if text in valid:
        return text

    normalized = text.upper().replace(" ", "")
    if field == "紧急度":
        mapping = {"A": "危急", "A类": "危急", "A级": "危急", "B": "紧急", "B类": "紧急", "B级": "紧急", "C": "一般", "C类": "一般", "C级": "一般", "D": "一般", "D类": "一般", "D级": "一般"}
        mapped = mapping.get(normalized)
        if mapped in valid:
            return mapped
    if field == "优先级别":
        mapping = {"A": "A级", "A类": "A级", "B": "B级", "B类": "B级", "C": "C级", "C类": "C级", "D": "D级", "D类": "D级"}
        mapped = mapping.get(normalized)
        if mapped in valid:
            return mapped
    if field == "系统/模块":
        inferred = infer_module(text, spec)
        if inferred:
            return inferred
    if field == "底稿类型":
        inferred = infer_draft_type(text, spec)
        if inferred:
            return inferred

    for option in valid:
        if option and (option in text or text in option):
            return option
    return text


def auto_infer_fields(
    text: str,
    spec: Optional[WorkbookSpec] = None,
    history_records: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, str]:
    module = infer_module(text, spec, history_records)
    impact = infer_impact(text, spec)
    urgency = infer_urgency(text, spec)
    draft_type = infer_draft_type(text, spec, history_records)
    return {
        "系统/模块": module,
        "底稿类型": draft_type,
        "影响度": impact,
        "紧急度": urgency,
        "优先级别": infer_priority(impact, urgency, spec, draft_type),
    }


def build_complete_record(
    title: str = "",
    module: str = "",
    tfs_id: str = "",
    impact: str = "",
    urgency: str = "",
    priority: str = "",
    draft_type: str = "",
    draft_status: str = "1.新收集",
    department: str = "",
    proposer: str = "",
    assignee: str = "",
    proposed_date: str = "",
    plan_date: str = "",
    change_date: str = "",
    actual_date: str = "",
    solution: str = "",
    ai_suggestion: str = "",
    screenshot: str = "",
    spec: Optional[WorkbookSpec] = None,
    history_records: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    inferred = auto_infer_fields(title, spec, history_records)
    module = coerce_dropdown_value("系统/模块", module, spec) or inferred.get("系统/模块", "")
    impact = coerce_dropdown_value("影响度", impact, spec) or inferred.get("影响度", "")
    urgency = coerce_dropdown_value("紧急度", urgency, spec) or inferred.get("紧急度", "")
    draft_type = coerce_dropdown_value("底稿类型", draft_type, spec) or inferred.get("底稿类型", "")
    priority = coerce_dropdown_value("优先级别", priority, spec) or infer_priority(impact, urgency, spec, draft_type)
    draft_status = coerce_dropdown_value("底稿状态", draft_status, spec) or draft_status
    # 日期统一成 YYYY-MM-DD（兼容 2026年9月3日 / 2026.08.04 / 2026/8/4 等写法）
    # 提出日期未显式提供时默认当天
    proposed_date = normalize_date(proposed_date) or date.today().strftime(DATE_INPUT_FORMAT)
    plan_date = normalize_date(plan_date)
    change_date = normalize_date(change_date)
    actual_date = normalize_date(actual_date)

    return {
        "序号": None,
        "tfs需求号": tfs_id,
        "系统/模块": module,
        "问题描述": title,
        "AI建议": ai_suggestion,
        "影响度": impact,
        "紧急度": urgency,
        "优先级别": priority,
        "底稿类型": draft_type,
        "底稿状态": draft_status,
        "解决办法": solution,
        "处理责任人": assignee,
        "提出科室": department,
        "提出人": proposer,
        "提出日期": proposed_date,
        "计划解决日期": plan_date,
        "变更计划日期(变更后日期)": change_date,
        "实际解决日期": actual_date,
        "错误截图": screenshot,
    }


def map_tfs_to_draft(tfs_work_item: Dict[str, Any], spec: Optional[WorkbookSpec] = None) -> Dict[str, Any]:
    fields = tfs_work_item.get("fields", {})
    title = fields.get("System.Title", "")
    description = fields.get("System.Description", "")
    text = f"{title} {description}"
    assigned_to = fields.get("System.AssignedTo", {})
    assignee = assigned_to.get("displayName", "") if isinstance(assigned_to, dict) else str(assigned_to or "")

    return build_complete_record(
        title=title,
        module=fields.get("Winning.Product.Name", fields.get("System.TeamProject", "")),
        tfs_id=str(tfs_work_item.get("id", "")),
        impact=infer_impact(text, spec),
        urgency=infer_urgency(text, spec),
        draft_type=fields.get("Winning.Demand.Classify", ""),
        assignee=assignee,
        spec=spec,
    )


def _similar_history_value(text: str, records: List[Dict[str, Any]], field: str, valid_values: List[str]) -> str:
    best_value = ""
    best_score = 0.0
    for record in records:
        desc = str(record.get("问题描述") or "")
        value = str(record.get(field) or "")
        if not desc or value not in valid_values:
            continue
        score = SequenceMatcher(None, text, desc).ratio()
        if score > best_score:
            best_score = score
            best_value = value
    return best_value if best_score >= 0.66 else ""
