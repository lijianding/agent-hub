#!/usr/bin/env python3
"""Bridge tfswps-query-person to the local KDocs CLI bundle."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


KDOCS_DIRECT_BIN = Path("/Users/mac/.local/bin/kdocs-cli")
KDOCS_SKILL_DIR = Path(__file__).resolve().parents[1] / "kdocs"
KDOCS_SKILL_SETUP_SH = KDOCS_SKILL_DIR / "scripts" / "setup.sh"
KDOCS_DOWNLOAD_DIR = Path("/Users/mac/Downloads/kdocs")
KDOCS_DOWNLOAD_SETUP_SH = KDOCS_DOWNLOAD_DIR / "scripts" / "setup.sh"
LINK_RE = re.compile(r"/l/([^/?#]+)")


class KDocsBridgeError(RuntimeError):
    pass


def print_json(value: Any) -> None:
    json.dump(value, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def command_exists(path: str) -> bool:
    return shutil.which(path) is not None


def resolve_cli_path() -> str:
    if KDOCS_DIRECT_BIN.exists():
        return str(KDOCS_DIRECT_BIN)
    if command_exists("kdocs-cli"):
        found = shutil.which("kdocs-cli")
        if found:
            return found
    installer = KDOCS_SKILL_SETUP_SH if KDOCS_SKILL_SETUP_SH.exists() else KDOCS_DOWNLOAD_SETUP_SH
    if not installer.exists():
        raise KDocsBridgeError(
            f"Missing installer: tried {KDOCS_SKILL_SETUP_SH} and {KDOCS_DOWNLOAD_SETUP_SH}"
        )
    subprocess.run(["bash", str(installer)], check=True)
    if KDOCS_DIRECT_BIN.exists():
        return str(KDOCS_DIRECT_BIN)
    found = shutil.which("kdocs-cli")
    if found:
        return found
    raise KDocsBridgeError("kdocs-cli install finished but binary was not found")


def extract_json_payload(stdout: str) -> Any:
    decoder = json.JSONDecoder()
    for idx, char in enumerate(stdout):
        if char not in "[{":
            continue
        try:
            value, _ = decoder.raw_decode(stdout[idx:])
            return value
        except json.JSONDecodeError:
            continue
    raise KDocsBridgeError(f"Failed to parse kdocs-cli JSON output:\n{stdout}")


def unwrap_data(payload: Any) -> Any:
    current = payload
    while isinstance(current, dict) and "data" in current:
        current = current["data"]
    return current


def run_cli(cli_path: str, service: str, action: str, payload: dict[str, Any]) -> Any:
    command = [cli_path, service, action, json.dumps(payload, ensure_ascii=False), "--output", "json"]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return extract_json_payload(result.stdout)


def parse_link_id(url: str) -> str:
    match = LINK_RE.search(url)
    if not match:
        raise KDocsBridgeError(f"Unsupported KDocs share URL: {url}")
    return match.group(1)


def normalize_ext(name: str) -> str:
    return Path(name).suffix.lower().lstrip(".")


def dense_matrix(range_data: list[dict[str, Any]], row_from: int, row_to: int, col_from: int, col_to: int) -> list[list[str]]:
    rows = row_to - row_from + 1
    cols = col_to - col_from + 1
    matrix = [["" for _ in range(cols)] for _ in range(rows)]
    for cell in range_data:
        text = str(cell.get("cellText", "")).strip()
        for row in range(cell.get("rowFrom", 0), cell.get("rowTo", 0) + 1):
            for col in range(cell.get("colFrom", 0), cell.get("colTo", 0) + 1):
                if row_from <= row <= row_to and col_from <= col <= col_to:
                    matrix[row - row_from][col - col_from] = text
    return matrix


def read_sheet_file(cli_path: str, file_id: str) -> dict[str, Any]:
    sheets_payload = run_cli(cli_path, "sheet", "get-sheets-info", {"file_id": file_id})
    sheets_detail = unwrap_data(sheets_payload)
    sheets_info = sheets_detail.get("detail", {}).get("sheetsInfo", []) or sheets_detail.get("sheetsInfo", [])
    tables: list[dict[str, Any]] = []
    for sheet in sheets_info:
        if not sheet.get("isVisible", True):
            continue
        row_from = int(sheet.get("rowFrom", 0))
        row_to = int(sheet.get("rowTo", row_from))
        col_from = int(sheet.get("colFrom", 0))
        col_to = int(sheet.get("colTo", col_from))
        range_payload = run_cli(
            cli_path,
            "sheet",
            "get-range-data",
            {
                "file_id": file_id,
                "sheetId": int(sheet["sheetId"]),
                "range": {
                    "rowFrom": row_from,
                    "rowTo": row_to,
                    "colFrom": col_from,
                    "colTo": col_to,
                },
            },
        )
        range_detail = unwrap_data(range_payload)
        range_data = range_detail.get("detail", {}).get("rangeData", []) or range_detail.get("rangeData", [])
        tables.append(
            {
                "sheetName": sheet.get("sheetName"),
                "sheetId": sheet.get("sheetId"),
                "sheetIdx": sheet.get("sheetIdx"),
                "rowFrom": row_from,
                "rowTo": row_to,
                "colFrom": col_from,
                "colTo": col_to,
                "values": dense_matrix(range_data, row_from, row_to, col_from, col_to),
                "rawRangeData": range_data,
            }
        )
    return {"kind": "sheet", "sheetsInfo": sheets_info, "tables": tables}


def read_otl_file(cli_path: str, file_id: str) -> dict[str, Any]:
    payload = run_cli(cli_path, "otl", "block-query", {"file_id": file_id, "params": {"blockIds": ["doc"]}})
    return {"kind": "otl", "content": unwrap_data(payload)}


def poll_read_file_content(cli_path: str, drive_id: str, file_id: str) -> dict[str, Any]:
    payload = {
        "drive_id": drive_id,
        "file_id": file_id,
        "format": "markdown",
        "include_elements": ["para", "table"],
        "mode": "async",
    }
    response = unwrap_data(run_cli(cli_path, "drive", "read-file-content", payload))
    for _ in range(8):
        data = response.get("data", response)
        task_status = data.get("task_status")
        if task_status == "success":
            return {"kind": "doc", "content": data}
        if task_status != "running":
            return {"kind": "doc", "content": data}
        payload["task_id"] = data["task_id"]
        response = unwrap_data(run_cli(cli_path, "drive", "read-file-content", payload))
    raise KDocsBridgeError("read-file-content did not finish after polling")


def resolve_share(cli_path: str, url: str) -> dict[str, Any]:
    link_id = parse_link_id(url)
    share_payload = run_cli(cli_path, "drive", "get-share-info", {"link_id": link_id})
    share = unwrap_data(share_payload)
    share_data = share.get("data", share)
    file_payload = run_cli(
        cli_path,
        "drive",
        "get-file-info",
        {"file_id": share_data["file_id"], "with_drive": True, "with_ext_attrs": True},
    )
    file_info = unwrap_data(file_payload)
    return {
        "url": url,
        "link_id": link_id,
        "share": share_data,
        "file": file_info.get("data", file_info),
    }


def read_share(cli_path: str, url: str) -> dict[str, Any]:
    resolved = resolve_share(cli_path, url)
    file_info = resolved["file"]
    ext = normalize_ext(file_info.get("name", ""))
    if ext in {"xls", "xlsx", "ksheet"}:
        content = read_sheet_file(cli_path, file_info["id"])
    elif ext == "otl":
        content = read_otl_file(cli_path, file_info["id"])
    else:
        content = poll_read_file_content(cli_path, file_info["drive_id"], file_info["id"])
    content.update(resolved)
    return content


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_doctor(args: argparse.Namespace) -> int:
    cli_path = resolve_cli_path()
    version = subprocess.run([cli_path, "version"], check=True, capture_output=True, text=True).stdout.strip()
    auth_raw = subprocess.run([cli_path, "auth", "status"], check=True, capture_output=True, text=True).stdout
    auth = extract_json_payload(auth_raw)
    print_json({"cli_path": cli_path, "version": version, "auth": auth})
    return 0


def cmd_read_share(args: argparse.Namespace) -> int:
    cli_path = resolve_cli_path()
    result = read_share(cli_path, args.url)
    if args.output:
        write_json(Path(args.output), result)
    print_json(result)
    return 0


def load_sources(path: Path) -> list[dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8")).get("sources", [])


def safe_stem(title: str) -> str:
    return re.sub(r"[^0-9A-Za-z\u4e00-\u9fff._-]+", "_", title).strip("_") or "source"


def cmd_read_source_set(args: argparse.Namespace) -> int:
    cli_path = resolve_cli_path()
    source_path = Path(args.source_json)
    output_dir = Path(args.output_dir)
    sources = load_sources(source_path)
    results: list[dict[str, Any]] = []
    for source in sources:
        source_result = {
            "title": source.get("title"),
            "line_hint": source.get("line_hint"),
            "files": [],
        }
        for idx, url in enumerate(source.get("urls", []), start=1):
            item = read_share(cli_path, url)
            source_result["files"].append(item)
            if args.output_dir:
                filename = f"{safe_stem(source.get('title', 'source'))}_{idx}.json"
                write_json(output_dir / filename, item)
        results.append(source_result)
    print_json({"source_json": str(source_path), "output_dir": str(output_dir), "results": results})
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="Check local kdocs-cli install and auth status.")
    doctor.set_defaults(func=cmd_doctor)

    read_share_parser = sub.add_parser("read-share", help="Resolve and export one KDocs shared link.")
    read_share_parser.add_argument("--url", required=True)
    read_share_parser.add_argument("--output")
    read_share_parser.set_defaults(func=cmd_read_share)

    read_source_set = sub.add_parser("read-source-set", help="Export every source defined in source-documents.json.")
    read_source_set.add_argument("--source-json", required=True)
    read_source_set.add_argument("--output-dir", required=True)
    read_source_set.set_defaults(func=cmd_read_source_set)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.strip() if exc.stderr else ""
        stdout = exc.stdout.strip() if exc.stdout else ""
        raise SystemExit(json.dumps({"ok": False, "returncode": exc.returncode, "stdout": stdout, "stderr": stderr}, ensure_ascii=False, indent=2))
    except KDocsBridgeError as exc:
        raise SystemExit(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
