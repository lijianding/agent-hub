"""
Parse free text, paragraphs, and text documents into work-paper records.
"""
from __future__ import annotations

import csv
import io
import re
from typing import Any, Dict, List, Optional

from diagnostics import warn_exc
from field_mapper import build_complete_record
from optimizer import clean_description
from schema import WorkbookSpec


NUMBERED_PATTERN = re.compile(r"^\s*(\d+)[\.、．)）]\s*")
MODULE_HEADER_PATTERN = re.compile(r"^\s*(.+?(?:系统|模块|科|站|室))\s*(?:问题|事项|需求|清单)?\s*[：:]\s*$")
MODULE_PREFIX_PATTERN = re.compile(r"^\s*(.+?(?:系统|模块|科|站|室))\s*[：:]\s*(.+)$")


def parse_memo(text: str, source_type: str = "text") -> List[Dict[str, str]]:
    if not text or not text.strip():
        return []
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()

    if source_type == "table" or "\t" in text:
        table_items = _parse_table(text)
        if table_items:
            return table_items

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) > 1:
        return _parse_lines(lines)

    numbered = _split_inline_numbered(text)
    if len(numbered) > 1:
        return [_parse_single_item(item) for item in numbered if item.strip()]

    return [_parse_single_item(text)]


def parse_memo_to_records(
    text: str,
    source_type: str = "text",
    module_override: str = "",
    assignee: str = "",
    department: str = "",
    proposer: str = "",
    spec: Optional[WorkbookSpec] = None,
    history_records: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    items = parse_memo(text, source_type)
    records: List[Dict[str, Any]] = []
    for item in items:
        title = item.get("问题描述", "")
        if not title:
            continue
        records.append(
            build_complete_record(
                title=title,
                module=module_override or item.get("系统/模块", ""),
                impact=item.get("影响度", ""),
                urgency=item.get("紧急度", ""),
                priority=item.get("优先级别", ""),
                draft_type=item.get("底稿类型", ""),
                assignee=assignee,
                department=department,
                proposer=proposer,
                spec=spec,
                history_records=history_records,
            )
        )
    return records


def _parse_lines(lines: List[str]) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    context_module = ""
    current: List[str] = []

    def flush():
        if not current:
            return
        parsed = _parse_single_item(" ".join(current), context_module=context_module)
        if parsed.get("问题描述"):
            items.append(parsed)
        current.clear()

    for line in lines:
        header = MODULE_HEADER_PATTERN.match(line)
        if header and len(line) <= 30:
            flush()
            context_module = header.group(1).strip()
            continue

        if NUMBERED_PATTERN.match(line):
            flush()
            current.append(NUMBERED_PATTERN.sub("", line).strip())
            continue

        prefix = MODULE_PREFIX_PATTERN.match(line)
        if prefix and len(prefix.group(2).strip()) >= 4:
            flush()
            items.append(_parse_single_item(line, context_module=context_module))
            continue

        # In work-paper collection notes each nonempty line is commonly one item.
        if _looks_like_separate_issue(line):
            flush()
            current.append(line)
            flush()
        else:
            current.append(line)

    flush()
    return items


def _split_inline_numbered(text: str) -> List[str]:
    parts = re.split(r"(?:^|\s)(?:\d+)[\.、．)）]\s*", text)
    return [part.strip() for part in parts if part.strip()]


def _parse_single_item(text: str, context_module: str = "") -> Dict[str, str]:
    text = clean_description(text)
    result = {"问题描述": text}
    match = MODULE_PREFIX_PATTERN.match(text)
    if match:
        result["系统/模块"] = match.group(1).strip()
        result["问题描述"] = clean_description(match.group(2).strip())
    elif context_module:
        result["系统/模块"] = context_module
    return result


def _parse_table(text: str) -> List[Dict[str, str]]:
    try:
        reader = csv.DictReader(io.StringIO(text), delimiter="\t")
        if reader.fieldnames and any("问题" in name or "描述" in name for name in reader.fieldnames):
            records: List[Dict[str, str]] = []
            for row in reader:
                record = {}
                for key, value in row.items():
                    if key and value:
                        record[key.strip()] = value.strip()
                if record:
                    records.append(record)
            return records
    except Exception as exc:
        warn_exc("结构化块解析", exc, "回退到逐行解析")

    items: List[Dict[str, str]] = []
    for line in text.splitlines():
        parts = [part.strip() for part in re.split(r"\t|\s{2,}", line) if part.strip()]
        if not parts:
            continue
        if any(part in ("系统", "模块", "问题描述", "影响度", "紧急度") for part in parts):
            continue
        items.append(_parse_single_item(" ".join(parts)))
    return items


def _looks_like_separate_issue(line: str) -> bool:
    if len(line) >= 8 and any(
        kw in line
        for kw in ("新增", "增加", "无法", "不显示", "不准确", "不及时", "要求", "需要", "能否", "统计", "联机", "对接")
    ):
        return True
    return False

