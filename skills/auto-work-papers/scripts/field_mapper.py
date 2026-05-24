"""
Field inference and record construction for implementation work papers.
"""
from __future__ import annotations

import re
from datetime import date
from difflib import SequenceMatcher
from typing import Any, Dict, Iterable, List, Optional

from schema import (
    DRAFT_TYPE_KEYWORDS,
    FALLBACK_DROP_DOWN_VALUES,
    IMPACT_KEYWORDS,
    MODULE_KEYWORDS,
    URGENCY_KEYWORDS,
    WorkbookSpec,
    normalize_field_name,
)


def _allowed(field: str, spec: Optional[WorkbookSpec] = None) -> List[str]:
    if spec:
        values = spec.valid_values(field)
        if values:
            return values
    return FALLBACK_DROP_DOWN_VALUES.get(field, [])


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
    for urgency, keywords in URGENCY_KEYWORDS.items():
        if urgency in valid and any(kw in text for kw in keywords):
            return urgency
    return "紧急" if "紧急" in valid else (valid[0] if valid else "")


def infer_priority(impact: str, urgency: str, spec: Optional[WorkbookSpec] = None) -> str:
    valid = _allowed("优先级别", spec)
    if impact == "高" and urgency == "危急" and "A级" in valid:
        return "A级"
    if (impact == "高" or urgency == "危急") and "B级" in valid:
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
    return {
        "系统/模块": module,
        "底稿类型": infer_draft_type(text, spec, history_records),
        "影响度": impact,
        "紧急度": urgency,
        "优先级别": infer_priority(impact, urgency, spec),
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
    screenshot: str = "",
    spec: Optional[WorkbookSpec] = None,
    history_records: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    inferred = auto_infer_fields(title, spec, history_records)
    module = coerce_dropdown_value("系统/模块", module, spec) or inferred.get("系统/模块", "")
    impact = coerce_dropdown_value("影响度", impact, spec) or inferred.get("影响度", "")
    urgency = coerce_dropdown_value("紧急度", urgency, spec) or inferred.get("紧急度", "")
    draft_type = coerce_dropdown_value("底稿类型", draft_type, spec) or inferred.get("底稿类型", "")
    priority = coerce_dropdown_value("优先级别", priority, spec) or infer_priority(impact, urgency, spec)
    draft_status = coerce_dropdown_value("底稿状态", draft_status, spec) or draft_status
    proposed_date = proposed_date or date.today().strftime("%Y\\%m\\%d")

    return {
        "序号": None,
        "tfs需求号": tfs_id,
        "系统/模块": module,
        "问题描述": title,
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

