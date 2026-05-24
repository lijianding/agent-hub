"""
Cloud document writers for the auto-work-papers web UI.

The local Excel workbook remains the source of truth for field order. Cloud
writers receive already reviewed records and convert them into provider
payloads that users can send after configuring their own application tokens.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Tuple

import requests
from kdocs_bridge import (
    KdocsBridgeError,
    build_read_request as build_kdocs_read_request,
    build_write_request as build_kdocs_write_request,
    read_range as read_kdocs_range,
    write_records as write_kdocs_records,
)


class CloudWriteError(RuntimeError):
    """Raised when a cloud document write cannot be completed."""


@dataclass
class CloudWriteResult:
    provider: str
    sent: bool
    message: str
    request: Dict[str, Any]
    response: Dict[str, Any] | None = None

    def as_dict(self) -> Dict[str, Any]:
        return {
            "provider": self.provider,
            "sent": self.sent,
            "message": self.message,
            "request": _sanitize(self.request),
            "response": self.response,
        }


def write_cloud_document(
    provider: str,
    records: List[Dict[str, Any]],
    fields: List[str],
    config: Dict[str, Any],
) -> CloudWriteResult:
    provider = (provider or "").strip().lower()
    if provider == "kingsoft":
        return write_kingsoft(records, fields, config)
    if provider == "tencent":
        return write_tencent(records, fields, config)
    raise CloudWriteError(f"不支持的云文档类型: {provider}")


def read_cloud_document(provider: str, config: Dict[str, Any]) -> CloudWriteResult:
    provider = (provider or "").strip().lower()
    preview_only = _truthy(config.get("preview_only", True))
    if provider == "kingsoft":
        if _use_kdocs_cli(config):
            request = _build_kdocs_cli_read_request(config)
        else:
            request = _build_kingsoft_read_request(config)
    elif provider == "tencent":
        request = _build_tencent_read_request(config)
    else:
        raise CloudWriteError(f"不支持的云文档类型: {provider}")

    if preview_only:
        return CloudWriteResult(
            provider=provider,
            sent=False,
            message="已生成云文档读取请求预览，未发送。",
            request=request,
        )

    response = _execute_cloud_request(provider, config, request, mode="read")
    return CloudWriteResult(
        provider=provider,
        sent=True,
        message="已完成云文档读取请求。",
        request=request,
        response=response,
    )


def write_kingsoft(records: List[Dict[str, Any]], fields: List[str], config: Dict[str, Any]) -> CloudWriteResult:
    mode = (config.get("mode") or "worksheet").strip()
    preview_only = _truthy(config.get("preview_only"))

    if _use_kdocs_cli(config):
        request = _build_kdocs_cli_write_request(records, fields, config)
    elif mode == "ksheet_records":
        request = _build_kingsoft_ksheet_request(records, fields, config)
    else:
        request = _build_kingsoft_worksheet_request(records, fields, config)

    if preview_only:
        return CloudWriteResult(
            provider="kingsoft",
            sent=False,
            message="已生成金山文档请求预览，未发送。",
            request=request,
        )

    response = _execute_cloud_request(
        "kingsoft",
        config,
        request,
        mode="write",
        records=records,
        fields=fields,
    )
    return CloudWriteResult(
        provider="kingsoft",
        sent=True,
        message="已向金山文档发送写入请求。",
        request=request,
        response=response,
    )


def write_tencent(records: List[Dict[str, Any]], fields: List[str], config: Dict[str, Any]) -> CloudWriteResult:
    preview_only = _truthy(config.get("preview_only"))
    request = _build_tencent_batch_update_request(records, fields, config)

    if preview_only:
        return CloudWriteResult(
            provider="tencent",
            sent=False,
            message="已生成腾讯文档 batchUpdate 请求预览，未发送。",
            request=request,
        )

    response = _send_request(request)
    return CloudWriteResult(
        provider="tencent",
        sent=True,
        message="已向腾讯文档发送 batchUpdate 请求。",
        request=request,
        response=response,
    )


def _build_kingsoft_worksheet_request(
    records: List[Dict[str, Any]],
    fields: List[str],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    access_token = _require(config, "access_token", "金山文档 access_token")
    endpoint_template = _require(
        config,
        "endpoint_template",
        "金山文档普通工作表接口地址模板",
    )
    file_token = _require(config, "file_token", "金山文档 file_token")
    sheet_idx = str(config.get("sheet_idx") or "0").strip()
    start_row = _int_config(config, "start_row", default=1)
    start_col = _int_config(config, "start_col", default=0)

    url = _render_template(endpoint_template, file_token=file_token, sheet_idx=sheet_idx)
    ranges = []
    for row_offset, record in enumerate(records):
        for col_offset, field in enumerate(fields):
            value = record.get(field, "")
            ranges.append(
                {
                    "op_type": "formula",
                    "row_from": start_row + row_offset,
                    "row_to": start_row + row_offset,
                    "col_from": start_col + col_offset,
                    "col_to": start_col + col_offset,
                    "formula": "" if value is None else str(value),
                }
            )

    return {
        "method": "POST",
        "url": url,
        "params": {"access_token": access_token},
        "headers": {"Content-Type": "application/json"},
        "json": {"ranges": ranges},
    }


def _build_kingsoft_ksheet_request(
    records: List[Dict[str, Any]],
    fields: List[str],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    access_token = _require(config, "access_token", "金山文档 access_token")
    endpoint_template = _require(
        config,
        "endpoint_template",
        "金山文档 KSheet 创建记录接口地址模板",
    )
    file_token = _require(config, "file_token", "金山文档 file_token")
    sheet_id = _require(config, "sheet_id", "金山文档 KSheet sheet_id")
    url = _render_template(endpoint_template, file_token=file_token, sheet_id=sheet_id)
    body_records = [{"fields": {field: _stringify(record.get(field)) for field in fields}} for record in records]
    return {
        "method": "POST",
        "url": url,
        "params": {"access_token": access_token},
        "headers": {"Content-Type": "application/json"},
        "json": {"records": body_records},
    }


def _build_kingsoft_read_request(config: Dict[str, Any]) -> Dict[str, Any]:
    access_token = _require(config, "access_token", "金山文档 access_token")
    endpoint_template = (
        config.get("read_endpoint_template")
        or config.get("endpoint_template")
        or ""
    )
    if not endpoint_template:
        raise CloudWriteError("请填写金山文档读取接口地址模板。")
    file_token = _require(config, "file_token", "金山文档 file_token")
    sheet_idx = str(config.get("sheet_idx") or "0").strip()
    sheet_id = str(config.get("sheet_id") or "").strip()
    url = _render_template(endpoint_template, file_token=file_token, sheet_idx=sheet_idx, sheet_id=sheet_id)
    return {
        "method": "GET",
        "url": url,
        "params": {
            "access_token": access_token,
            "row_from": str(config.get("read_row_from") or config.get("start_row") or "1"),
            "row_to": str(config.get("read_row_to") or config.get("start_row") or "1"),
            "col_from": str(config.get("read_col_from") or config.get("start_col") or "0"),
            "col_to": str(config.get("read_col_to") or config.get("start_col") or "0"),
        },
        "headers": {"Content-Type": "application/json"},
    }


def _build_kdocs_cli_write_request(
    records: List[Dict[str, Any]],
    fields: List[str],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    request = build_kdocs_write_request(records, fields, config)
    return {
        "transport": "kdocs_cli",
        "command": "sheet.update-range-data",
        "cli_path": request["cli_path"],
        "file_id": request["file_id"],
        "sheet_id": request.get("sheet_id"),
        "sheet_idx": request.get("sheet_idx"),
        "sheet_name": request.get("sheet_name"),
        "start_row": request["start_row"],
        "start_col": request["start_col"],
        "record_count": request["record_count"],
        "field_count": len(fields),
        "payload": {
            "file_id": request["file_id"],
            "rangeData": request["range_data"],
        },
    }


def _build_kdocs_cli_read_request(config: Dict[str, Any]) -> Dict[str, Any]:
    request = build_kdocs_read_request(config)
    return {
        "transport": "kdocs_cli",
        "command": "sheet.get-range-data",
        "cli_path": request["cli_path"],
        "file_id": request["file_id"],
        "sheet_id": request.get("sheet_id"),
        "sheet_idx": request.get("sheet_idx"),
        "sheet_name": request.get("sheet_name"),
        "payload": {
            "file_id": request["file_id"],
            "range": request["range"],
        },
    }


def _build_tencent_batch_update_request(
    records: List[Dict[str, Any]],
    fields: List[str],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    access_token = _require(config, "access_token", "腾讯文档 Access Token")
    client_id = _require(config, "client_id", "腾讯文档 Client ID")
    open_id = _require(config, "open_id", "腾讯文档 Open ID")
    file_id = _require(config, "file_id", "腾讯文档 fileId")
    sheet_id = _require(config, "sheet_id", "腾讯文档 sheetId")
    start_row = _int_config(config, "start_row", default=1)
    start_col = _int_config(config, "start_col", default=0)

    rows = []
    for record in records:
        rows.append(
            {
                "values": [
                    {"cellValue": {"text": _stringify(record.get(field))}}
                    for field in fields
                ]
            }
        )

    endpoint = (
        config.get("endpoint_template")
        or "https://docs.qq.com/openapi/spreadsheet/v3/files/{file_id}/batchUpdate"
    )
    url = _render_template(endpoint, file_id=file_id)
    body = {
        "requests": [
            {
                "updateRangeRequest": {
                    "sheetId": sheet_id,
                    "gridData": {
                        "startRow": start_row,
                        "startColumn": start_col,
                        "rows": rows,
                    },
                }
            }
        ]
    }
    return {
        "method": "POST",
        "url": url,
        "headers": {
            "Access-Token": access_token,
            "Client-Id": client_id,
            "Open-Id": open_id,
            "Content-Type": "application/json",
        },
        "json": body,
    }


def _build_tencent_read_request(config: Dict[str, Any]) -> Dict[str, Any]:
    access_token = _require(config, "access_token", "腾讯文档 Access Token")
    client_id = _require(config, "client_id", "腾讯文档 Client ID")
    open_id = _require(config, "open_id", "腾讯文档 Open ID")
    file_id = _require(config, "file_id", "腾讯文档 fileId")
    sheet_id = str(config.get("sheet_id") or "").strip()
    endpoint = config.get("read_endpoint_template") or config.get("endpoint_template")
    if not endpoint:
        raise CloudWriteError("请填写腾讯文档读取接口地址模板。")
    url = _render_template(endpoint, file_id=file_id, sheet_id=sheet_id)
    return {
        "method": "GET",
        "url": url,
        "headers": {
            "Access-Token": access_token,
            "Client-Id": client_id,
            "Open-Id": open_id,
            "Content-Type": "application/json",
        },
        "params": {
            "startRow": str(config.get("read_row_from") or config.get("start_row") or "1"),
            "endRow": str(config.get("read_row_to") or config.get("start_row") or "1"),
            "startColumn": str(config.get("read_col_from") or config.get("start_col") or "0"),
            "endColumn": str(config.get("read_col_to") or config.get("start_col") or "0"),
        },
    }


def _send_request(request: Dict[str, Any]) -> Dict[str, Any]:
    method = request.get("method", "POST")
    try:
        resp = requests.request(
            method,
            request["url"],
            params=request.get("params"),
            headers=request.get("headers"),
            json=request.get("json"),
            timeout=30,
        )
    except requests.RequestException as exc:
        raise CloudWriteError(f"云文档请求失败: {exc}") from exc

    text = resp.text[:4000]
    parsed: Any
    try:
        parsed = resp.json()
    except ValueError:
        parsed = text

    if resp.status_code >= 400:
        raise CloudWriteError(f"云文档接口返回 HTTP {resp.status_code}: {text}")

    return {
        "status_code": resp.status_code,
        "body": parsed,
    }


def _execute_cloud_request(
    provider: str,
    config: Dict[str, Any],
    request: Dict[str, Any],
    mode: str,
    records: List[Dict[str, Any]] | None = None,
    fields: List[str] | None = None,
) -> Dict[str, Any]:
    if provider == "kingsoft" and _use_kdocs_cli(config):
        try:
            if mode == "read":
                return read_kdocs_range(config)
            return write_kdocs_records(records or [], fields or [], config)
        except KdocsBridgeError as exc:
            raise CloudWriteError(str(exc)) from exc
    return _send_request(request)


def _render_template(template: str, **values: str) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace("{" + key + "}", str(value))
    return rendered


def _stringify(value: Any) -> str:
    if value is None:
        return ""
    return str(value)


def _require(config: Dict[str, Any], key: str, label: str) -> str:
    value = str(config.get(key) or "").strip()
    if not value:
        raise CloudWriteError(f"缺少配置: {label}")
    return value


def _int_config(config: Dict[str, Any], key: str, default: int) -> int:
    raw = config.get(key)
    if raw is None or str(raw).strip() == "":
        return default
    try:
        return int(raw)
    except (TypeError, ValueError) as exc:
        raise CloudWriteError(f"{key} 必须是整数") from exc


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in {"1", "true", "yes", "on", "y"}


def _use_kdocs_cli(config: Dict[str, Any]) -> bool:
    transport = str(config.get("transport") or "").strip().lower()
    return transport in {"kdocs_cli", "kdocs-cli", "cli"}


def _sanitize(data: Any) -> Any:
    if isinstance(data, dict):
        sanitized = {}
        for key, value in data.items():
            lowered = key.lower()
            if lowered in {"access_token", "access-token", "authorization"}:
                sanitized[key] = _mask(value)
            elif lowered in {"params", "headers"} and isinstance(value, dict):
                sanitized[key] = _sanitize(value)
            else:
                sanitized[key] = _sanitize(value)
        return sanitized
    if isinstance(data, list):
        return [_sanitize(item) for item in data]
    return data


def _mask(value: Any) -> str:
    text = str(value or "")
    if len(text) <= 8:
        return "***"
    return f"{text[:4]}...{text[-4:]}"
