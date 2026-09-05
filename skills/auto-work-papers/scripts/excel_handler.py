"""
Excel read/write operations that preserve the real implementation workbook.
"""
from __future__ import annotations

import os
import shutil
from copy import copy
from datetime import date, datetime
from typing import Any, Dict, List, Optional

import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.worksheet import Worksheet

from diagnostics import warn_exc
from schema import DATE_INPUT_FORMAT, WorkbookSpec, normalize_field_name, normalize_record_keys
from workbook_format import (
    get_column_letter_safe,
    get_worksheet,
    load_workbook_safe,
    read_header_map,
    read_workbook_spec,
    find_actual_last_row,
)


def add_data_rows(
    ws: Worksheet,
    records: List[Dict[str, Any]],
    spec: WorkbookSpec,
    dry_run: bool = False,
) -> int:
    if not records:
        return -1

    actual_last = find_actual_last_row(ws, spec.headers)
    start_row = actual_last + 1
    seq_col = spec.headers.get("序号", 1)
    last_serial = _last_serial(ws, seq_col, actual_last)

    if dry_run:
        return start_row

    template_row = spec.template_row
    for offset, raw_record in enumerate(records):
        record = normalize_record_keys(raw_record)
        row = start_row + offset
        _copy_row_format(ws, template_row, row, spec.max_column)

        for field, col in spec.headers.items():
            cell = ws.cell(row=row, column=col)
            value = record.get(field)
            if field == "序号":
                value = last_serial + offset + 1
            if field in spec.date_fields and value:
                value = _format_date_value(value)
            cell.value = value

        if ws.cell(row=row, column=seq_col).value is None:
            ws.cell(row=row, column=seq_col).value = last_serial + offset + 1

    return start_row


def write_records_to_excel(
    filepath: str,
    records: List[Dict[str, Any]],
    dry_run: bool = False,
    spec: Optional[WorkbookSpec] = None,
) -> int:
    if not records:
        print("没有数据需要写入")
        return -1

    spec = spec or read_workbook_spec(filepath)
    wb = load_workbook_safe(filepath)
    ws = get_worksheet(wb, spec.sheet_name)

    print(f"已读取实施底稿格式: {spec.sheet_name} / {len(spec.headers)} 个字段")
    for field, col in sorted(spec.headers.items(), key=lambda kv: kv[1]):
        print(f"  {get_column_letter_safe(col)} → {field}")

    actual_last = find_actual_last_row(ws, spec.headers)
    print(f"当前实际末行: {actual_last}")
    start_row = add_data_rows(ws, records, spec, dry_run=dry_run)

    if dry_run:
        print("--- 预览模式 ---")
        print(f"将写入 {len(records)} 条记录，起始行: {start_row}")
        _print_preview(records, start_row)
        wb.close()
        return start_row

    end_row = start_row + len(records) - 1
    extend_data_validations(ws, spec, end_row)
    _extend_autofilter(ws, end_row)
    wb.save(filepath)
    wb.close()
    print(f"已成功写入 {len(records)} 条记录 (行 {start_row} - {end_row})")
    return start_row


def init_output_file(output_path: str, template_path: Optional[str] = None):
    if os.path.exists(output_path):
        print(f"文件已存在，跳过初始化: {output_path}")
        return
    if not template_path or not os.path.exists(template_path):
        raise FileNotFoundError("初始化需要指定存在的实施底稿模板文件")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    shutil.copy2(template_path, output_path)
    clear_data_rows(output_path)
    print(f"已从模板初始化空白实施底稿: {output_path}")


def clear_data_rows(filepath: str):
    wb = load_workbook_safe(filepath)
    ws = get_worksheet(wb)
    spec = read_workbook_spec(filepath, ws.title)
    last_row = find_actual_last_row(ws, spec.headers)
    for row in range(2, last_row + 1):
        for col in range(1, ws.max_column + 1):
            ws.cell(row=row, column=col).value = None
    extend_data_validations(ws, spec, 1000)
    wb.save(filepath)
    wb.close()


def extend_data_validations(ws: Worksheet, spec: WorkbookSpec, end_row: int):
    if end_row < 2:
        return
    ws.data_validations.dataValidation.clear()
    for field, values in spec.dropdowns.items():
        col = spec.headers.get(field)
        if not col or not values:
            continue
        col_letter = get_column_letter_safe(col)
        dv = DataValidation(type="list", formula1=f'"{",".join(values)}"', allow_blank=True)
        dv.error = "请选择实施底稿下拉列表中的值"
        dv.errorTitle = "输入无效"
        dv.sqref = f"{col_letter}2:{col_letter}{max(end_row, 1000)}"
        ws.add_data_validation(dv)


def _extend_autofilter(ws: Worksheet, end_row: int):
    if not ws.auto_filter.ref:
        return
    try:
        from openpyxl.utils.cell import range_boundaries

        min_col, min_row, max_col, max_row = range_boundaries(ws.auto_filter.ref)
        if end_row > max_row:
            start = f"{get_column_letter_safe(min_col)}{min_row}"
            finish = f"{get_column_letter_safe(max_col)}{end_row}"
            ws.auto_filter.ref = f"{start}:{finish}"
    except Exception as exc:
        warn_exc("自动筛选范围扩展", exc, "保留原筛选范围")
        return


def _copy_row_format(ws: Worksheet, template_row: int, target_row: int, max_column: int):
    source_dim = ws.row_dimensions[template_row]
    target_dim = ws.row_dimensions[target_row]
    target_dim.height = source_dim.height
    target_dim.hidden = source_dim.hidden

    for col in range(1, max_column + 1):
        source = ws.cell(row=template_row, column=col)
        target = ws.cell(row=target_row, column=col)
        if source.has_style:
            target.font = copy(source.font)
            target.fill = copy(source.fill)
            target.border = copy(source.border)
            target.alignment = copy(source.alignment)
            target.number_format = source.number_format
            target.protection = copy(source.protection)


def _last_serial(ws: Worksheet, seq_col: int, actual_last: int) -> int:
    last_serial = 0
    for row in range(2, actual_last + 1):
        value = ws.cell(row=row, column=seq_col).value
        if value is not None and isinstance(value, (int, float)) and float(value) == int(value):
            last_serial = max(last_serial, int(value))
    return last_serial


def _format_date_value(value: Any) -> str:
    if isinstance(value, datetime):
        return value.strftime(DATE_INPUT_FORMAT)
    if isinstance(value, date):
        return value.strftime(DATE_INPUT_FORMAT)
    if isinstance(value, str):
        return value.strip().replace("/", "\\").replace("-", "\\")
    return str(value) if value else ""


def _print_preview(records: List[Dict[str, Any]], start_row: int):
    for offset, record in enumerate(records):
        print(f"\n  行{start_row + offset}:")
        for field in ["问题描述", "系统/模块", "底稿类型", "影响度", "紧急度", "优先级别", "底稿状态"]:
            value = record.get(field)
            if value:
                print(f"    {field}: {value}")

