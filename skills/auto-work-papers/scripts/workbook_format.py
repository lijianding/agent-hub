"""
Workbook format discovery for auto-work-papers.

All write-time rules come from output/实施底稿.xlsx: headers, data validation
lists, date columns, copied styles, hidden columns, row heights, and filters.
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, Iterable, List, Optional

import openpyxl
from openpyxl.utils import get_column_letter, range_boundaries
from openpyxl.worksheet.worksheet import Worksheet

from diagnostics import warn_exc
from schema import (
    DEFAULT_TEMPLATE_ROW,
    FALLBACK_DROP_DOWN_VALUES,
    HEADER_ROW,
    MAX_GAP,
    REQUIRED_FIELDS,
    SHEET_NAME,
    WorkbookSpec,
    normalize_field_name,
    normalize_record_keys,
)


def load_workbook_safe(filepath: str) -> openpyxl.Workbook:
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"文件不存在: {filepath}")
    return openpyxl.load_workbook(filepath)


def get_worksheet(wb: openpyxl.Workbook, sheet_name: str = SHEET_NAME) -> Worksheet:
    if sheet_name in wb.sheetnames:
        return wb[sheet_name]
    return wb[wb.sheetnames[0]]


def read_header_map(ws: Worksheet) -> Dict[str, int]:
    header_map: Dict[str, int] = {}
    for col in range(1, ws.max_column + 1):
        val = ws.cell(row=HEADER_ROW, column=col).value
        field = normalize_field_name(val)
        if field:
            header_map[field] = col
    return header_map


def read_workbook_spec(filepath: str, sheet_name: str = SHEET_NAME) -> WorkbookSpec:
    wb = load_workbook_safe(filepath)
    ws = get_worksheet(wb, sheet_name)
    header_map = read_header_map(ws)
    original_headers = {
        normalize_field_name(ws.cell(row=HEADER_ROW, column=col).value): str(ws.cell(row=HEADER_ROW, column=col).value or "")
        for col in range(1, ws.max_column + 1)
        if normalize_field_name(ws.cell(row=HEADER_ROW, column=col).value)
    }
    dropdowns = extract_dropdown_values(ws, header_map)
    for field, values in FALLBACK_DROP_DOWN_VALUES.items():
        if field in header_map and field not in dropdowns:
            dropdowns[field] = list(values)

    date_fields = detect_date_fields(ws, header_map)
    template_row = choose_template_row(ws, header_map)
    spec = WorkbookSpec(
        path=filepath,
        sheet_name=ws.title,
        headers=header_map,
        original_headers=original_headers,
        dropdowns=dropdowns,
        required_fields=[f for f in REQUIRED_FIELDS if f in header_map],
        date_fields=date_fields,
        template_row=template_row,
        max_column=ws.max_column,
        autofilter_ref=ws.auto_filter.ref,
    )
    wb.close()
    return spec


def choose_template_row(ws: Worksheet, header_map: Dict[str, int]) -> int:
    actual_last = find_actual_last_row(ws, header_map)
    if actual_last >= DEFAULT_TEMPLATE_ROW:
        return DEFAULT_TEMPLATE_ROW
    return min(DEFAULT_TEMPLATE_ROW, ws.max_row)


def detect_date_fields(ws: Worksheet, header_map: Dict[str, int]) -> List[str]:
    date_fields: List[str] = []
    for field, col in header_map.items():
        header = field
        fmt = str(ws.cell(row=DEFAULT_TEMPLATE_ROW, column=col).number_format or "")
        if "日期" in header or "时间" in header or re.search(r"[ymd年月日]", fmt, re.I):
            date_fields.append(field)
    return date_fields


def extract_dropdown_values(ws: Worksheet, header_map: Dict[str, int]) -> Dict[str, List[str]]:
    col_to_field = {col: field for field, col in header_map.items()}
    dropdowns: Dict[str, List[str]] = {}
    for dv in ws.data_validations.dataValidation:
        if dv.type != "list":
            continue
        values = parse_validation_formula(ws, dv.formula1)
        if not values:
            continue
        for col in columns_from_sqref(str(dv.sqref)):
            field = col_to_field.get(col)
            if field:
                dropdowns[field] = values
    return dropdowns


def parse_validation_formula(ws: Worksheet, formula: Any) -> List[str]:
    if not formula:
        return []
    text = str(formula).strip()
    if text.startswith('"') and text.endswith('"'):
        inner = text[1:-1]
        return [v.strip() for v in inner.split(",") if v.strip()]

    # Simple sheet range support, e.g. 'Sheet 1'!$A$1:$A$5
    range_text = text.lstrip("=")
    if "!" in range_text:
        sheet_name, ref = range_text.split("!", 1)
        sheet_name = sheet_name.strip("'")
    else:
        sheet_name, ref = ws.title, range_text
    try:
        target_ws = ws.parent[sheet_name]
        min_col, min_row, max_col, max_row = range_boundaries(ref.replace("$", ""))
    except Exception as exc:
        warn_exc(f"下拉区域解析（{sheet_name}!{ref}）", exc, "按无下拉项处理")
        return []

    values: List[str] = []
    for row in range(min_row, max_row + 1):
        for col in range(min_col, max_col + 1):
            val = target_ws.cell(row=row, column=col).value
            if val is not None and str(val).strip():
                values.append(str(val).strip())
    return values


def columns_from_sqref(sqref: str) -> List[int]:
    columns: List[int] = []
    for part in sqref.split():
        try:
            min_col, _min_row, max_col, _max_row = range_boundaries(part)
        except Exception as exc:
            warn_exc(f"下拉单元格片段解析（{part}）", exc, "跳过该片段")
            continue
        columns.extend(range(min_col, max_col + 1))
    return sorted(set(columns))


def find_actual_last_row(ws: Worksheet, header_map: Optional[Dict[str, int]] = None) -> int:
    header_map = header_map or read_header_map(ws)
    seq_col = header_map.get("序号", 1)
    desc_col = header_map.get("问题描述", 4)
    last_data_row = HEADER_ROW

    for row in range(HEADER_ROW + 1, ws.max_row + 1):
        seq_val = ws.cell(row=row, column=seq_col).value
        desc_val = ws.cell(row=row, column=desc_col).value
        has_seq = seq_val is not None and isinstance(seq_val, (int, float)) and float(seq_val) == int(seq_val)
        has_desc = desc_val is not None and str(desc_val).strip() != ""

        if has_seq or has_desc:
            if row - last_data_row > MAX_GAP and last_data_row > HEADER_ROW:
                return last_data_row
            last_data_row = row
            continue

        gap_confirmed = True
        for offset in range(1, 11):
            check_row = row + offset
            if check_row > ws.max_row:
                break
            check_seq = ws.cell(row=check_row, column=seq_col).value
            check_desc = ws.cell(row=check_row, column=desc_col).value
            if (check_seq is not None and isinstance(check_seq, (int, float))) or (
                check_desc is not None and str(check_desc).strip() != ""
            ):
                gap_confirmed = False
                break
        if gap_confirmed:
            return last_data_row

    return last_data_row


def read_existing_records(filepath: str, limit: Optional[int] = None, sheet_name: str = SHEET_NAME) -> List[Dict[str, Any]]:
    wb = load_workbook_safe(filepath)
    ws = get_worksheet(wb, sheet_name)
    header_map = read_header_map(ws)
    last_row = find_actual_last_row(ws, header_map)
    records: List[Dict[str, Any]] = []
    start_row = HEADER_ROW + 1
    if limit and last_row - start_row + 1 > limit:
        start_row = last_row - limit + 1

    for row in range(start_row, last_row + 1):
        record: Dict[str, Any] = {}
        has_value = False
        for field, col in header_map.items():
            value = ws.cell(row=row, column=col).value
            if value is not None and str(value).strip() != "":
                has_value = True
            record[field] = value
        if has_value:
            records.append(normalize_record_keys(record))
    wb.close()
    return records


def get_column_letter_safe(col: int) -> str:
    return get_column_letter(col)


def missing_required_headers(spec: WorkbookSpec) -> List[str]:
    return [field for field in REQUIRED_FIELDS if field not in spec.headers]

