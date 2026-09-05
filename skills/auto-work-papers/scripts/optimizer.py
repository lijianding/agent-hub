"""
Normalize and improve recognized content before writing work papers.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from field_mapper import (
    auto_infer_fields,
    coerce_dropdown_value,
    infer_priority,
)
from schema import WorkbookSpec, normalize_record_keys


NOISE_PATTERNS = [
    r"^\s*[-*•]+",
    r"^\s*\d+[\.、．)）]\s*",
    r"\s+",
]


def optimize_records(
    records: List[Dict[str, Any]],
    spec: WorkbookSpec,
    history_records: Optional[List[Dict[str, Any]]] = None,
    standard_text: str = "",
) -> List[Dict[str, Any]]:
    return [
        optimize_record(record, spec=spec, history_records=history_records or [], standard_text=standard_text)
        for record in records
    ]


def optimize_record(
    record: Dict[str, Any],
    spec: WorkbookSpec,
    history_records: Optional[List[Dict[str, Any]]] = None,
    standard_text: str = "",
) -> Dict[str, Any]:
    record = normalize_record_keys(record)
    fixed = dict(record)
    raw_desc = str(fixed.get("问题描述") or fixed.get("title") or "").strip()
    desc = clean_description(raw_desc)
    desc = improve_description(desc)
    fixed["问题描述"] = desc

    inferred = auto_infer_fields(desc, spec=spec, history_records=history_records)
    for field in ("系统/模块", "影响度", "紧急度", "优先级别", "底稿类型", "底稿状态"):
        current = coerce_dropdown_value(field, fixed.get(field, ""), spec)
        if current and current in (spec.valid_values(field) or [current]):
            fixed[field] = current
        elif field in inferred:
            fixed[field] = inferred[field]

    if not fixed.get("优先级别"):
        fixed["优先级别"] = infer_priority(fixed.get("影响度", ""), fixed.get("紧急度", ""),
                                           spec, fixed.get("底稿类型", ""))

    if fixed.get("底稿类型") == "报表单据类" and any(kw in desc for kw in ("新增", "增加", "支持", "能否")):
        if "新增需求类" in spec.valid_values("底稿类型"):
            fixed["底稿类型"] = "新增需求类"

    if not fixed.get("底稿状态"):
        status_values = spec.valid_values("底稿状态")
        fixed["底稿状态"] = "1.新收集" if "1.新收集" in status_values else (status_values[0] if status_values else "")

    return fixed


def clean_description(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"^[\s:：]+", "", text)
    text = re.sub(r"^(问题|需求|描述)\s*[:：]\s*", "", text)
    text = re.sub(r"^\s*[-*•]+", "", text)
    text = re.sub(r"^\s*\d+[\.、．)）]\s*", "", text)
    text = text.replace("不准备", "不准确")
    text = text.replace("五号 ip", "5号IP")
    text = text.replace("ip", "IP")
    text = re.sub(r"\s+", " ", text).strip()
    text = text.strip("；;。")
    return text


def improve_description(text: str) -> str:
    if not text:
        return text

    text = re.sub(r"^(.+?系统)\s*[问题事项清单：:]+", "", text).strip()
    text = text.replace("，缩短延迟", "，需缩短同步延迟")
    text = text.replace("签名缩小", "签名显示需缩小")
    text = text.replace("前面增加超声", "选项前需增加“超声”")
    text = text.replace("无法录入多条", "无法录入多条记录")
    text = text.replace("需要在后面补录", "需支持在后续位置补录")

    text = re.sub(r"需要确认(.+?)能否", r"需确认\1是否", text)
    if "能否" in text and not any(kw in text for kw in ("需确认", "需支持")):
        text = text.replace("能否", "需确认是否可以")

    # Keep one complete sentence for Excel readability.
    if text and text[-1] not in "。.!?！？":
        text = text + "。"
    return text
