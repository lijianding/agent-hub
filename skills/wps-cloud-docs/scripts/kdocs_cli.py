#!/usr/bin/env python3
"""CLI helpers for WPS/KDocs cloud documents."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone

from kdocs_client import KDocsClient, KDocsError
from resolve_link import resolve


def print_json(value: object) -> None:
    json.dump(value, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def cmd_probe(args: argparse.Namespace) -> int:
    client = KDocsClient.from_env()
    print_json({"link": resolve(args.url), "client": client.probe()})
    return 0


def cmd_request(args: argparse.Namespace) -> int:
    client = KDocsClient.from_env()
    body = json.loads(args.body) if args.body else None
    print_json(client.request(args.method, args.path, body))
    return 0


def cmd_append_test(args: argparse.Namespace) -> int:
    client = KDocsClient.from_env()
    if not client.access_token:
        raise KDocsError("Missing WPS_ACCESS_TOKEN. API-only mode requires an access token and will not use local browser/plugin editing.")

    text = args.text or f"Codex write test {datetime.now(timezone.utc).isoformat()}"
    if not args.path:
        raise KDocsError("API append-test needs --path for the target tenant/document endpoint.")

    payload = {"text": text, "url": args.url}
    print_json(client.request("POST", args.path, payload))
    return 0


def cmd_update_cells(args: argparse.Namespace) -> int:
    client = KDocsClient.from_env()
    body = {
        "ranges": [
            {
                "op_type": args.op_type,
                "row_from": args.row,
                "row_to": args.row + max(args.row_span, 1),
                "col_from": args.col,
                "col_to": args.col + max(args.col_span, 1),
                "formula": args.value,
            }
        ]
    }
    path = f"/api/v1/openapi/ksheet/{args.file_token}/sheets/{args.sheet_idx}/cells"
    print_json({"request": {"method": "POST", "path": path, "body": body}, "response": client.request("POST", path, body)})
    return 0


def cmd_create_records(args: argparse.Namespace) -> int:
    client = KDocsClient.from_env()
    fields = json.loads(args.fields_json)
    body = {"records": [{"fields": fields}]}
    prefix = "dbt" if args.dbt else "ksheet"
    path = f"/api/v1/openapi/{prefix}/{args.file_token}/sheets/{args.sheet_id}/records"
    print_json({"request": {"method": "POST", "path": path, "body": body}, "response": client.request("POST", path, body)})
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="WPS/KDocs cloud document helpers.")
    sub = parser.add_subparsers(dest="command", required=True)

    probe = sub.add_parser("probe", help="Inspect local config and parse a shared link.")
    probe.add_argument("url")
    probe.set_defaults(func=cmd_probe)

    request = sub.add_parser("request", help="Call a configured WPS Open Platform endpoint.")
    request.add_argument("method")
    request.add_argument("path")
    request.add_argument("--body")
    request.set_defaults(func=cmd_request)

    append = sub.add_parser("append-test", help="Append a test payload via an API endpoint template.")
    append.add_argument("url")
    append.add_argument("--text")
    append.add_argument("--path")
    append.set_defaults(func=cmd_append_test)

    update_cells = sub.add_parser("update-cells", help="Update KSheet worksheet cells through official API.")
    update_cells.add_argument("--file-token", required=True)
    update_cells.add_argument("--sheet-idx", default="0")
    update_cells.add_argument("--row", required=True, type=int)
    update_cells.add_argument("--col", required=True, type=int)
    update_cells.add_argument("--value", required=True)
    update_cells.add_argument("--row-span", default=1, type=int)
    update_cells.add_argument("--col-span", default=1, type=int)
    update_cells.add_argument("--op-type", default="formula")
    update_cells.set_defaults(func=cmd_update_cells)

    create_records = sub.add_parser("create-records", help="Create KSheet or DBT records through official API.")
    create_records.add_argument("--file-token", required=True)
    create_records.add_argument("--sheet-id", required=True)
    create_records.add_argument("--fields-json", required=True)
    create_records.add_argument("--dbt", action="store_true", help="Use DBT lightweight-table records endpoint.")
    create_records.set_defaults(func=cmd_create_records)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except KDocsError as exc:
        print_json({"ok": False, "error": str(exc)})
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
