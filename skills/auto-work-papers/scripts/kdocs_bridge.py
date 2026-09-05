#!/usr/bin/env python3
"""
Bridge helpers for writing auto-work-papers records into KDocs worksheets
through the locally installed kdocs-cli.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import shutil
import subprocess
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List

import tempfile

from schema import WorkbookSpec, normalize_field_name, normalize_record_keys


class KdocsBridgeError(RuntimeError):
    """Raised when kdocs-cli invocation or configuration fails."""


def discover_kdocs_cli(path_override: str | None = None) -> str:
    candidates = []
    if path_override:
        candidates.append(path_override)
    env_path = os.environ.get("KDOCS_CLI_PATH")
    if env_path:
        candidates.append(env_path)
    candidates.extend(
        [
            shutil.which("kdocs-cli") or "",
            str(Path.home() / ".local" / "bin" / "kdocs-cli"),
        ]
    )
    for candidate in candidates:
        if candidate and Path(candidate).expanduser().exists():
            return str(Path(candidate).expanduser())
    raise KdocsBridgeError(
        "未找到 kdocs-cli。请先运行 /Users/mac/Downloads/kdocs/scripts/setup.sh 安装，"
        "或在配置中填写 cli_path。"
    )


def auth_status(cli_path: str | None = None) -> Dict[str, Any]:
    return _run_kdocs_cli(discover_kdocs_cli(cli_path), ["auth", "status"])


def read_cloud_workbook_spec(config: Dict[str, Any]) -> WorkbookSpec:
    cli_path = discover_kdocs_cli(_string_config(config, "cli_path") or None)
    file_id = _resolve_file_id(cli_path, config)
    sheet = _resolve_sheet(
        cli_path,
        file_id,
        _optional_int(config, "sheet_id"),
        _optional_int(config, "sheet_idx"),
        _string_config(config, "sheet_name") or None,
    )
    header_payload = {
        "file_id": file_id,
        "sheetId": sheet["sheetId"],
        "range": {
            "rowFrom": int(sheet.get("rowFrom", 0)),
            "rowTo": int(sheet.get("rowFrom", 0)),
            "colFrom": int(sheet.get("colFrom", 0)),
            "colTo": int(sheet.get("colTo", 0)),
        },
    }
    header_result = _run_kdocs_cli(cli_path, ["sheet", "get-range-data"], header_payload)
    headers: Dict[str, int] = {}
    original_headers: Dict[str, str] = {}
    for cell in _range_cells(header_result):
        field = normalize_field_name(cell.get("cellText") or cell.get("originalCellValue"))
        if field:
            col = int(cell.get("colFrom", 0)) + 1
            headers[field] = col
            original_headers[field] = str(cell.get("cellText") or cell.get("originalCellValue") or "")

    dropdowns = _read_cloud_dropdowns(cli_path, file_id, sheet["sheetId"], headers)
    date_fields = [
        field
        for field, col in headers.items()
        if "日期" in field or _looks_like_date_format(_sample_cell_format(cli_path, file_id, sheet["sheetId"], col - 1))
    ]
    return WorkbookSpec(
        path=f"kdocs://{file_id}",
        sheet_name=str(sheet.get("sheetName") or ""),
        headers=headers,
        original_headers=original_headers,
        dropdowns=dropdowns,
        required_fields=[field for field in ["问题描述", "系统/模块", "底稿类型", "底稿状态"] if field in headers],
        date_fields=date_fields,
        template_row=2,
        max_column=max(headers.values()) if headers else 0,
        autofilter_ref=None,
    )


def append_records(records: List[Dict[str, Any]], spec: WorkbookSpec, config: Dict[str, Any]) -> Dict[str, Any]:
    cli_path = discover_kdocs_cli(_string_config(config, "cli_path") or None)
    auth = auth_status(cli_path)
    if not auth.get("authenticated"):
        raise KdocsBridgeError("kdocs-cli 尚未登录。请先执行 kdocs-cli auth login 或 auth set-token。")
    file_id = _resolve_file_id(cli_path, config)
    sheet = _resolve_sheet(
        cli_path,
        file_id,
        _optional_int(config, "sheet_id"),
        _optional_int(config, "sheet_idx"),
        _string_config(config, "sheet_name") or None,
    )
    start_row = _next_cloud_row(cli_path, file_id, sheet["sheetId"], sheet, spec)
    last_serial = _last_cloud_serial(cli_path, file_id, sheet["sheetId"], sheet, spec)
    fields = spec.ordered_fields()
    range_data: List[Dict[str, Any]] = []
    for row_offset, raw_record in enumerate(records):
        record = normalize_record_keys(raw_record)
        row = start_row + row_offset
        row_range_data: List[Dict[str, Any]] = []
        for field in fields:
            col = spec.headers[field] - 1
            value = _coerce_cloud_cell_value(field, record.get(field), last_serial + row_offset + 1)
            if field == "序号":
                value = last_serial + row_offset + 1
            row_range_data.append(
                {
                    "opType": "formula",
                    "rowFrom": row,
                    "rowTo": row,
                    "colFrom": col,
                    "colTo": col,
                    "formula": str(value),
                }
            )
        row_range_data.extend(_data_row_format_ops(row, spec))
        payload = {"file_id": file_id, "sheetId": sheet["sheetId"], "rangeData": row_range_data}
        write_result = _run_kdocs_cli(cli_path, ["sheet", "update-range-data"], payload)
        verify_payload = {
            "file_id": file_id,
            "sheetId": sheet["sheetId"],
            "range": {"rowFrom": row, "rowTo": row, "colFrom": 0, "colTo": max(spec.max_column - 1, 0)},
        }
        verify_result = _run_kdocs_cli(cli_path, ["sheet", "get-range-data"], verify_payload)
        if not _row_contains_value(verify_result, row, spec.headers.get("问题描述", 4) - 1):
            raise KdocsBridgeError(f"金山文档第 {row + 1} 行写入后回读为空，已停止继续写入。")
        range_data.extend(row_range_data)
    verify_range = _verify_range_from_write(range_data)
    verify_result = _run_kdocs_cli(
        cli_path,
        ["sheet", "get-range-data"],
        {"file_id": file_id, "sheetId": sheet["sheetId"], "range": verify_range},
    )

    # Upload and embed screenshot images as floating images in the sheet
    screenshot_results = _embed_screenshots(
        cli_path, file_id, sheet, records, spec, start_row,
    )

    return {
        "auth": _sanitize_auth(auth),
        "sheet": sheet,
        "write": write_result,
        "verify": verify_result,
        "start_row": start_row,
        "end_row": start_row + len(records) - 1,
        "screenshots": screenshot_results,
    }


def build_write_request(
    records: List[Dict[str, Any]],
    fields: List[str],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    file_id = _resolve_file_id(discover_kdocs_cli(_string_config(config, "cli_path") or None), config)
    if not file_id:
        raise KdocsBridgeError("缺少配置: 金山文档 file_id")
    start_row = _int_config(config, "start_row", default=1)
    start_col = _int_config(config, "start_col", default=0)
    range_data = []
    for row_offset, record in enumerate(records):
        for col_offset, field in enumerate(fields):
            range_data.append(
                {
                    "opType": "formula",
                    "rowFrom": start_row + row_offset,
                    "rowTo": start_row + row_offset,
                    "colFrom": start_col + col_offset,
                    "colTo": start_col + col_offset,
                    "formula": "" if record.get(field) is None else str(record.get(field)),
                }
            )
    return {
        "cli_path": discover_kdocs_cli(_string_config(config, "cli_path") or None),
        "file_id": file_id,
        "sheet_id": _optional_int(config, "sheet_id"),
        "sheet_idx": _optional_int(config, "sheet_idx"),
        "sheet_name": _string_config(config, "sheet_name") or None,
        "start_row": start_row,
        "start_col": start_col,
        "fields": list(fields),
        "record_count": len(records),
        "range_data": range_data,
    }


def build_read_request(config: Dict[str, Any]) -> Dict[str, Any]:
    cli_path = discover_kdocs_cli(_string_config(config, "cli_path") or None)
    file_id = _resolve_file_id(cli_path, config)
    read_row_from = _int_config(config, "read_row_from", default=_int_config(config, "start_row", default=1))
    read_row_to = _int_config(config, "read_row_to", default=read_row_from)
    read_col_from = _int_config(config, "read_col_from", default=_int_config(config, "start_col", default=0))
    read_col_to = _int_config(config, "read_col_to", default=read_col_from)
    return {
        "cli_path": cli_path,
        "file_id": file_id,
        "sheet_id": _optional_int(config, "sheet_id"),
        "sheet_idx": _optional_int(config, "sheet_idx"),
        "sheet_name": _string_config(config, "sheet_name") or None,
        "range": {
            "rowFrom": read_row_from,
            "rowTo": read_row_to,
            "colFrom": read_col_from,
            "colTo": read_col_to,
        },
    }


def write_records(
    records: List[Dict[str, Any]],
    fields: List[str],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    request = build_write_request(records, fields, config)
    auth = auth_status(request["cli_path"])
    if not auth.get("authenticated"):
        raise KdocsBridgeError("kdocs-cli 尚未登录。请先执行 kdocs-cli auth login 或 auth set-token。")
    sheet = _resolve_sheet(
        request["cli_path"],
        request["file_id"],
        request["sheet_id"],
        request["sheet_idx"],
        request["sheet_name"],
    )
    payload = {
        "file_id": request["file_id"],
        "sheetId": sheet["sheetId"],
        "rangeData": request["range_data"],
    }
    write_result = _run_kdocs_cli(request["cli_path"], ["sheet", "update-range-data"], payload)
    verify_range = _verify_range_from_write(request["range_data"])
    verify_payload = {
        "file_id": request["file_id"],
        "sheetId": sheet["sheetId"],
        "range": verify_range,
    }
    verify_result = _run_kdocs_cli(request["cli_path"], ["sheet", "get-range-data"], verify_payload)
    return {
        "auth": _sanitize_auth(auth),
        "sheet": sheet,
        "write": write_result,
        "verify": verify_result,
        "verify_range": verify_range,
    }


def read_range(config: Dict[str, Any]) -> Dict[str, Any]:
    request = build_read_request(config)
    auth = auth_status(request["cli_path"])
    if not auth.get("authenticated"):
        raise KdocsBridgeError("kdocs-cli 尚未登录。请先执行 kdocs-cli auth login 或 auth set-token。")
    sheet = _resolve_sheet(
        request["cli_path"],
        request["file_id"],
        request["sheet_id"],
        request["sheet_idx"],
        request["sheet_name"],
    )
    payload = {
        "file_id": request["file_id"],
        "sheetId": sheet["sheetId"],
        "range": request["range"],
    }
    data = _run_kdocs_cli(request["cli_path"], ["sheet", "get-range-data"], payload)
    return {
        "auth": _sanitize_auth(auth),
        "sheet": sheet,
        "range": request["range"],
        "data": data,
    }


def _resolve_sheet(
    cli_path: str,
    file_id: str,
    sheet_id: int | None,
    sheet_idx: int | None,
    sheet_name: str | None,
) -> Dict[str, Any]:
    sheets_result = _run_kdocs_cli(cli_path, ["sheet", "get-sheets-info"], {"file_id": file_id})
    sheets = sheets_result.get("sheetsInfo") or sheets_result.get("detail", {}).get("sheetsInfo") or []
    if not sheets:
        raise KdocsBridgeError("未能读取金山文档工作表信息，请确认 file_id 是否正确且账号有权限。")
    if sheet_id is not None:
        for sheet in sheets:
            if int(sheet.get("sheetId")) == sheet_id:
                return sheet
        raise KdocsBridgeError(f"未找到 sheet_id={sheet_id} 对应的工作表。")
    if sheet_name:
        for sheet in sheets:
            if str(sheet.get("sheetName") or "").strip() == sheet_name:
                return sheet
        raise KdocsBridgeError(f"未找到工作表: {sheet_name}")
    if sheet_idx is not None:
        for sheet in sheets:
            if int(sheet.get("sheetIdx", -1)) == sheet_idx:
                return sheet
        raise KdocsBridgeError(f"未找到 sheet_idx={sheet_idx} 对应的工作表。")
    return sheets[0]


def _verify_range_from_write(range_data: List[Dict[str, Any]]) -> Dict[str, int]:
    rows = [int(item["rowFrom"]) for item in range_data] + [int(item["rowTo"]) for item in range_data]
    cols = [int(item["colFrom"]) for item in range_data] + [int(item["colTo"]) for item in range_data]
    return {
        "rowFrom": min(rows),
        "rowTo": max(rows),
        "colFrom": min(cols),
        "colTo": max(cols),
    }


def _run_kdocs_cli(cli_path: str, args: List[str], payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
    command = [cli_path, *args]
    tmp_path: str | None = None
    if payload is not None:
        payload_json = json.dumps(payload, ensure_ascii=False)
        # Large payloads (e.g. base64-encoded images) must go via --file to
        # avoid "Argument list too long" errors from the OS shell.
        if len(payload_json) > 100_000:
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".json", delete=False, encoding="utf-8"
            ) as tf:
                tf.write(payload_json)
                tmp_path = tf.name
            command.extend(["--file", tmp_path])
        else:
            command.append(payload_json)
    command.append("--compact")
    result = subprocess.run(command, capture_output=True, text=True)
    # Clean up temp file if one was created
    if tmp_path is not None:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        message = stderr or stdout or f"kdocs-cli 执行失败，退出码 {result.returncode}"
        raise KdocsBridgeError(message)
    raw = (result.stdout or "").strip()
    if not raw:
        return {}
    try:
        return _unwrap_response(json.loads(raw))
    except json.JSONDecodeError as exc:
        raise KdocsBridgeError(f"kdocs-cli 返回了无法解析的 JSON: {raw[:500]}") from exc


def _sanitize_auth(auth: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(auth, dict):
        return {}
    return {
        "authenticated": bool(auth.get("authenticated")),
        "source": auth.get("source"),
        "keychain": {
            key: value
            for key, value in (auth.get("keychain") or {}).items()
            if key != "token"
        },
    }


def _unwrap_response(data: Dict[str, Any]) -> Dict[str, Any]:
    current: Any = data
    for _ in range(4):
        if isinstance(current, dict) and "data" in current and (
            current.get("code") == 0 or current.get("message") in {"成功", "ok"} or current.get("msg") == "ok"
        ):
            current = current.get("data")
            continue
        break
    return current if isinstance(current, dict) else {"value": current}


def _resolve_file_id(cli_path: str, config: Dict[str, Any]) -> str:
    file_id = _string_config(config, "file_id") or _string_config(config, "file_token")
    if file_id:
        return file_id
    url = _string_config(config, "url") or _string_config(config, "kdocs_url")
    link_id = _string_config(config, "link_id")
    if not link_id and url:
        link_id = url.rstrip("/").split("/")[-1]
    if not link_id:
        raise KdocsBridgeError("缺少配置: 金山文档 file_id 或 url/link_id")
    info = _run_kdocs_cli(cli_path, ["drive", "get-share-info"], {"link_id": link_id})
    file_id = str(info.get("file_id") or "").strip()
    if not file_id:
        raise KdocsBridgeError("未能从分享链接解析 file_id")
    return file_id


def _range_cells(result: Dict[str, Any]) -> List[Dict[str, Any]]:
    return result.get("rangeData") or result.get("detail", {}).get("rangeData") or []


def _read_cloud_dropdowns(cli_path: str, file_id: str, sheet_id: int, headers: Dict[str, int]) -> Dict[str, List[str]]:
    dropdowns: Dict[str, List[str]] = {}
    for field, one_based_col in headers.items():
        try:
            result = _run_kdocs_cli(
                cli_path,
                ["sheet", "get-data-validations"],
                {
                    "file_id": file_id,
                    "worksheet_id": sheet_id,
                    "col_from": one_based_col - 1,
                    "col_to": one_based_col - 1,
                    "row_from": 1,
                    "row_to": 199,
                },
            )
        except KdocsBridgeError:
            continue
        infos = result.get("infos") or result.get("data", {}).get("infos") or result.get("data_validations") or []
        values: List[str] = []
        for info in infos:
            raw = info.get("value_str") or info.get("formula1") or ""
            values.extend([item.strip() for item in str(raw).strip('"').split(",") if item.strip()])
        if values:
            dropdowns[field] = list(dict.fromkeys(values))
    return dropdowns


def _sample_cell_format(cli_path: str, file_id: str, sheet_id: int, col: int) -> str:
    result = _run_kdocs_cli(
        cli_path,
        ["sheet", "get-range-data"],
        {"file_id": file_id, "sheetId": sheet_id, "range": {"rowFrom": 0, "rowTo": 1, "colFrom": col, "colTo": col}},
    )
    for cell in _range_cells(result):
        fmt = str(cell.get("numFormat") or "")
        if fmt:
            return fmt
    return ""


def _looks_like_date_format(fmt: str) -> bool:
    return bool(fmt and any(mark in fmt for mark in ("yyyy", "年", "m", "d", "日")))


def _next_cloud_row(cli_path: str, file_id: str, sheet_id: int, sheet: Dict[str, Any], spec: WorkbookSpec) -> int:
    desc_col = spec.headers.get("问题描述", 4) - 1
    seq_col = spec.headers.get("序号", 1) - 1
    row_to = max(int(sheet.get("rowTo", 1)), 1)
    row_to = max(row_to, 1000)
    result = _run_kdocs_cli(
        cli_path,
        ["sheet", "get-range-data"],
        {"file_id": file_id, "sheetId": sheet_id, "range": {"rowFrom": 1, "rowTo": row_to, "colFrom": min(seq_col, desc_col), "colTo": max(seq_col, desc_col)}},
    )
    last = 0
    for cell in _range_cells(result):
        text = str(cell.get("cellText") or cell.get("originalCellValue") or "").strip()
        if text:
            last = max(last, int(cell.get("rowFrom", 0)))
    return last + 1


def _last_cloud_serial(cli_path: str, file_id: str, sheet_id: int, sheet: Dict[str, Any], spec: WorkbookSpec) -> int:
    seq_col = spec.headers.get("序号", 1) - 1
    row_to = max(int(sheet.get("rowTo", 1)), 1)
    row_to = max(row_to, 1000)
    result = _run_kdocs_cli(
        cli_path,
        ["sheet", "get-range-data"],
        {"file_id": file_id, "sheetId": sheet_id, "range": {"rowFrom": 1, "rowTo": row_to, "colFrom": seq_col, "colTo": seq_col}},
    )
    last = 0
    for cell in _range_cells(result):
        raw = str(cell.get("cellText") or cell.get("originalCellValue") or "").strip()
        if raw.isdigit():
            last = max(last, int(raw))
    return last


def _coerce_cloud_cell_value(field: str, value: Any, serial: int) -> Any:
    if field == "序号":
        return serial
    if value is None:
        return ""
    if field in {"提出日期", "计划解决日期", "变更计划日期(变更后日期)", "实际解决日期"}:
        if value == "":
            return ""
        return _excel_serial_date(value)
    return value


def _excel_serial_date(value: Any) -> Any:
    if isinstance(value, datetime):
        dt = value.date()
    elif isinstance(value, date):
        dt = value
    else:
        text = str(value).strip()
        if not text:
            return ""
        text = text.replace("\\", "-").replace("/", "-").replace("年", "-").replace("月", "-").replace("日", "")
        parts = [part for part in text.split("-") if part]
        if len(parts) < 3:
            return value
        try:
            dt = date(int(parts[0]), int(parts[1]), int(parts[2]))
        except ValueError:
            return value
    return (dt - date(1899, 12, 30)).days


def _data_row_format_ops(row: int, spec: WorkbookSpec) -> List[Dict[str, Any]]:
    ops: List[Dict[str, Any]] = []
    for field, one_based_col in spec.headers.items():
        col = one_based_col - 1
        xf = _data_cell_xf(field)
        ops.append(
            {
                "opType": "format",
                "rowFrom": row,
                "rowTo": row,
                "colFrom": col,
                "colTo": col,
                "xf": xf,
            }
        )
    return ops


def _data_cell_xf(field: str) -> Dict[str, Any]:
    # 日期列统一显示为 YYYY-MM-DD（-分隔）。值本身存日期序列号，格式层决定显示。
    numfmt = "yyyy-mm-dd;@" if field in {
        "提出日期",
        "计划解决日期",
        "变更计划日期(变更后日期)",
        "实际解决日期",
    } else "G/通用格式"
    return {
        "alcH": 1,
        "alcV": 1,
        "wrap": True,
        "numfmt": numfmt,
        "font": {
            "name": "等线",
            "dyHeight": 240,
            "color": {"type": 2, "value": 4278190080, "tint": 0},
        },
        "fill": {
            "type": 1,
            "back": {"type": 2, "value": 4294967295, "tint": 0},
            "fore": {"type": 255, "value": 0, "tint": 0},
        },
        "dgLeft": 1,
        "dgRight": 1,
        "dgTop": 1,
        "dgBottom": 1,
        "clrLeft": {"type": 2, "value": 4278190080, "tint": 0},
        "clrRight": {"type": 2, "value": 4278190080, "tint": 0},
        "clrTop": {"type": 2, "value": 4278190080, "tint": 0},
        "clrBottom": {"type": 2, "value": 4278190080, "tint": 0},
    }


def _row_contains_value(result: Dict[str, Any], row: int, col: int) -> bool:
    for cell in _range_cells(result):
        if int(cell.get("rowFrom", -1)) == row and int(cell.get("colFrom", -1)) == col:
            return bool(str(cell.get("cellText") or cell.get("originalCellValue") or "").strip())
    return False


# ---------------------------------------------------------------------------
# Screenshot / image embedding helpers
# ---------------------------------------------------------------------------

def _is_image_path(value: Any) -> bool:
    """Check whether a field value points to an existing local image file."""
    if not value or not isinstance(value, str):
        return False
    path = Path(value).expanduser()
    if not path.exists() or not path.is_file():
        return False
    return path.suffix.lower() in {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}


def _upload_image_attachment(cli_path: str, file_id: str, image_path: str) -> str:
    """Upload a local image as a document attachment and return its object_id."""
    path = Path(image_path).expanduser()
    if not path.exists():
        raise KdocsBridgeError(f"截图文件不存在: {image_path}")

    with open(path, "rb") as fh:
        content_b64 = base64.b64encode(fh.read()).decode("ascii")

    mime_type, _ = mimetypes.guess_type(str(path))
    if not mime_type:
        mime_type = "image/jpeg" if path.suffix.lower() in {".jpg", ".jpeg"} else "image/png"

    result = _run_kdocs_cli(
        cli_path,
        ["drive", "upload-attachment"],
        {
            "file_id": file_id,
            "filename": path.name,
            "content_base64": content_b64,
            "content_type": mime_type,
        },
    )
    object_id = str(result.get("object_id") or result.get("attachment_id") or "").strip()
    if not object_id:
        raise KdocsBridgeError(f"上传截图未返回 object_id，响应: {json.dumps(result, ensure_ascii=False)[:300]}")
    return object_id


def _insert_float_image(
    cli_path: str,
    file_id: str,
    sheet: Dict[str, Any],
    attachment_id: str,
    row: int,
    col: int,
) -> Dict[str, Any]:
    """
    Insert a floating image anchored near the given cell position.

    Pixel estimates:
    - Column width ~72 px (default)
    - Row height ~24 px (data row), header row ~30 px
    - Image: 180 × 120 px (fits within a standard cell area)
    """
    sheet_id = int(sheet.get("sheetId", 0))
    x_pos = col * 72
    y_pos = (row + 1) * 24  # +1 accounts for header row height difference

    return _run_kdocs_cli(
        cli_path,
        ["sheet", "create-float-images"],
        {
            "file_id": file_id,
            "worksheet_id": sheet_id,
            "sheet_id": sheet_id,
            "tag": "sheet_pic_type_attachment",
            "attachment_id": attachment_id,
            "x_pos": x_pos,
            "y_pos": y_pos,
            "width": 180,
            "height": 120,
        },
    )


def _embed_screenshots(
    cli_path: str,
    file_id: str,
    sheet: Dict[str, Any],
    records: List[Dict[str, Any]],
    spec: WorkbookSpec,
    start_row: int,
) -> List[Dict[str, Any]]:
    """
    Walk through records and embed screenshots.

    Strategy (three layers):
      1. API upload + float image insert (best effort)
      2. Write image file path/basename as cell text (reliable fallback)
      3. Graceful skip when no screenshot column exists

    Searches for screenshot column in order: 错误截图, AI建议, 截图, 图片
    """
    results: List[Dict[str, Any]] = []
    screenshot_col = spec.headers.get("错误截图")

    # Fallback column detection
    if screenshot_col is None:
        for alt in ("AI建议", "ai建议", "截图", "图片"):
            screenshot_col = spec.headers.get(alt)
            if screenshot_col is not None:
                break

    if screenshot_col is None:
        return results  # no matching column; nothing to do

    screenshot_col_zero = screenshot_col - 1
    sheet_id = int(sheet.get("sheetId", 0))

    for row_offset, raw_record in enumerate(records):
        record = normalize_record_keys(raw_record)
        screenshot_value = record.get("错误截图") or record.get("AI建议") or ""

        if not _is_image_path(screenshot_value):
            continue

        row = start_row + row_offset
        image_path = str(screenshot_value)
        img_basename = os.path.basename(image_path)

        embed_error = None
        # ── Layer 1: Try API upload + float image ──
        try:
            object_id = _upload_image_attachment(cli_path, file_id, image_path)
            float_result = _insert_float_image(
                cli_path, file_id, sheet, object_id, row, screenshot_col_zero
            )
            results.append(
                {
                    "row": row,
                    "col": screenshot_col_zero,
                    "image_path": image_path,
                    "object_id": object_id,
                    "float_result": float_result,
                    "method": "float-image",
                }
            )
            continue
        except KdocsBridgeError as exc:
            embed_error = str(exc)[:200]

        # ── Layer 2: Write file path as cell text ──
        try:
            cell_payload = {
                "file_id": file_id,
                "sheetId": sheet_id,
                "rangeData": [
                    {
                        "opType": "formula",
                        "rowFrom": row,
                        "rowTo": row,
                        "colFrom": screenshot_col_zero,
                        "colTo": screenshot_col_zero,
                        "formula": img_basename,
                    }
                ],
            }
            _run_kdocs_cli(cli_path, ["sheet", "update-range-data"], cell_payload)
            results.append(
                {
                    "row": row,
                    "col": screenshot_col_zero,
                    "image_path": image_path,
                    "method": "cell-text",
                    "cell_value": img_basename,
                }
            )
        except KdocsBridgeError as exc:
            results.append(
                {
                    "row": row,
                    "col": screenshot_col_zero,
                    "image_path": image_path,
                    "error": f"both upload and text write failed: {embed_error}; {exc}",
                }
            )

    return results


def _string_config(config: Dict[str, Any], key: str) -> str:
    return str(config.get(key) or "").strip()


def _int_config(config: Dict[str, Any], key: str, default: int) -> int:
    raw = config.get(key)
    if raw is None or str(raw).strip() == "":
        return default
    try:
        return int(str(raw).strip())
    except ValueError as exc:
        raise KdocsBridgeError(f"{key} 必须是整数") from exc


def _optional_int(config: Dict[str, Any], key: str) -> int | None:
    raw = config.get(key)
    if raw is None or str(raw).strip() == "":
        return None
    try:
        return int(str(raw).strip())
    except ValueError as exc:
        raise KdocsBridgeError(f"{key} 必须是整数") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="kdocs-cli bridge for auto-work-papers")
    subparsers = parser.add_subparsers(dest="command", required=True)

    auth_parser = subparsers.add_parser("auth-status", help="show kdocs auth status")
    auth_parser.add_argument("--cli-path")

    read_parser = subparsers.add_parser("read-range", help="read a worksheet range")
    read_parser.add_argument("--config", required=True, help="JSON config object")

    write_parser = subparsers.add_parser("write-records", help="write records into worksheet")
    write_parser.add_argument("--config", required=True, help="JSON config object")
    write_parser.add_argument("--fields", required=True, help="JSON string array")
    write_parser.add_argument("--records", required=True, help="JSON string array")

    args = parser.parse_args()
    if args.command == "auth-status":
        print(json.dumps(auth_status(args.cli_path), ensure_ascii=False, indent=2))
        return
    if args.command == "read-range":
        print(json.dumps(read_range(json.loads(args.config)), ensure_ascii=False, indent=2))
        return
    if args.command == "write-records":
        config = json.loads(args.config)
        fields = json.loads(args.fields)
        records = json.loads(args.records)
        print(json.dumps(write_records(records, fields, config), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
