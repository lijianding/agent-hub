#!/usr/bin/env python3
"""
Bridge helpers for writing auto-work-papers records into KDocs worksheets
through the locally installed kdocs-cli.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List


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


def build_write_request(
    records: List[Dict[str, Any]],
    fields: List[str],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    file_id = _string_config(config, "file_id") or _string_config(config, "file_token")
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
    file_id = _string_config(config, "file_id") or _string_config(config, "file_token")
    if not file_id:
        raise KdocsBridgeError("缺少配置: 金山文档 file_id")
    read_row_from = _int_config(config, "read_row_from", default=_int_config(config, "start_row", default=1))
    read_row_to = _int_config(config, "read_row_to", default=read_row_from)
    read_col_from = _int_config(config, "read_col_from", default=_int_config(config, "start_col", default=0))
    read_col_to = _int_config(config, "read_col_to", default=read_col_from)
    return {
        "cli_path": discover_kdocs_cli(_string_config(config, "cli_path") or None),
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
    sheets = sheets_result.get("sheetsInfo") or sheets_result.get("data", {}).get("sheetsInfo") or []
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
    command = [cli_path, *args, "--output", "json"]
    if payload is not None:
        command.extend(["--args", json.dumps(payload, ensure_ascii=False)])
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        message = stderr or stdout or f"kdocs-cli 执行失败，退出码 {result.returncode}"
        raise KdocsBridgeError(message)
    raw = (result.stdout or "").strip()
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise KdocsBridgeError(f"kdocs-cli 返回了无法解析的 JSON: {raw[:500]}") from exc


def _sanitize_auth(auth: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(auth, dict):
        return {}
    return {
        "authenticated": bool(auth.get("authenticated")),
        "source": auth.get("source"),
        "keychain": auth.get("keychain"),
        "token": auth.get("token"),
    }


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
