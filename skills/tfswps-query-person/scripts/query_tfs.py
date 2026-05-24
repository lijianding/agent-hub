#!/usr/bin/env python3
"""Bridge tfswps-query-person to WinCode's built-in TFS 2018 MCP."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


WINCODE_SETTINGS = Path("/Users/mac/WinCode/.claude/settings.json")
DEFAULT_MCP_SERVER = Path(
    "/Applications/WinCode.app/Contents/Resources/claude-config/mcp-plugins/tfs-mcp-builtin/mcp-server.js"
)
DEFAULT_MAPPING = Path(__file__).resolve().parents[1] / "references" / "tfs-mapping.json"

ROLE_FIELD_PATTERNS = {
    "product_owner": [
        re.compile(r"(prod|product|demand|需求|产品).*(leader|owner|负责人|经理)", re.I),
        re.compile(r"(leader|owner|负责人|经理).*(prod|product|demand|需求|产品)", re.I),
    ],
    "dev_owner": [
        re.compile(r"(dev|develop|研发|开发|技术).*(leader|owner|负责人|接口人)", re.I),
        re.compile(r"(leader|owner|负责人|接口人).*(dev|develop|研发|开发|技术)", re.I),
    ],
    "test_owner": [
        re.compile(r"(test|qa|quality|测试|质量).*(leader|owner|负责人|接口人)", re.I),
        re.compile(r"(leader|owner|负责人|接口人).*(test|qa|quality|测试|质量)", re.I),
    ],
}


class TfsBridgeError(RuntimeError):
    pass


def print_json(value: Any) -> None:
    json.dump(value, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def mask_env(env: dict[str, str]) -> dict[str, str]:
    masked: dict[str, str] = {}
    for key, value in env.items():
        if not value:
            masked[key] = ""
        elif "PAT" in key.upper() or "TOKEN" in key.upper():
            masked[key] = f"{value[:4]}...{len(value)}chars"
        else:
            masked[key] = value
    return masked


def load_mcp_config(mapping_path: Path = DEFAULT_MAPPING) -> dict[str, Any]:
    mapping = load_json(mapping_path) if mapping_path.exists() else {}
    mcp = mapping.get("mcp", {})
    settings_path = Path(mcp.get("settings_path") or WINCODE_SETTINGS)
    server_path = Path(mcp.get("server_path") or DEFAULT_MCP_SERVER)
    settings = load_json(settings_path) if settings_path.exists() else {}
    server_config = settings.get("mcpServers", {}).get(mcp.get("name", "tfs2018"), {})
    env = {}
    env.update(server_config.get("env", {}))
    env.update({key: value for key, value in os.environ.items() if key.startswith("TFS_")})
    return {
        "settings_path": str(settings_path),
        "server_path": str(server_path),
        "env": env,
        "mapping": mapping,
    }


class McpClient:
    def __init__(self, server_path: str, env: dict[str, str], timeout: float = 30.0):
        if not shutil.which("node"):
            raise TfsBridgeError("Node.js is required to run the WinCode TFS MCP server")
        if not Path(server_path).exists():
            raise TfsBridgeError(f"TFS MCP server not found: {server_path}")
        merged_env = os.environ.copy()
        merged_env.update(env)
        self.process = subprocess.Popen(
            ["node", server_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            env=merged_env,
            bufsize=1,
        )
        self.next_id = 1
        self.timeout = timeout

    def close(self) -> None:
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.process.kill()

    def request(self, method: str, params: dict[str, Any] | None = None) -> Any:
        if not self.process.stdin or not self.process.stdout:
            raise TfsBridgeError("MCP process is not available")
        request_id = self.next_id
        self.next_id += 1
        payload = {"jsonrpc": "2.0", "id": request_id, "method": method}
        if params is not None:
            payload["params"] = params
        self.process.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
        self.process.stdin.flush()

        deadline = dt.datetime.now().timestamp() + self.timeout
        while dt.datetime.now().timestamp() < deadline:
            line = self.process.stdout.readline()
            if not line:
                if self.process.poll() is not None:
                    raise TfsBridgeError(f"MCP process exited with code {self.process.returncode}")
                continue
            try:
                response = json.loads(line)
            except json.JSONDecodeError:
                continue
            if response.get("id") != request_id:
                continue
            if "error" in response:
                raise TfsBridgeError(response["error"].get("message", str(response["error"])))
            return response.get("result")
        raise TfsBridgeError(f"MCP request timed out: {method}")

    def initialize(self) -> Any:
        return self.request("initialize", {})

    def list_tools(self) -> list[dict[str, Any]]:
        return self.request("tools/list", {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        result = self.request("tools/call", {"name": name, "arguments": arguments})
        content = result.get("content", []) if isinstance(result, dict) else []
        if content and content[0].get("type") == "text":
            text = content[0].get("text", "")
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return text
        return result


def with_client(config: dict[str, Any]) -> McpClient:
    client = McpClient(config["server_path"], config["env"])
    client.initialize()
    return client


def target_date(value: str | None) -> dt.date:
    if value:
        return dt.date.fromisoformat(value)
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()


def month_window_days(day: dt.date) -> int:
    first = day.replace(day=1)
    return max((day - first).days + 1, 1)


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, dict):
        return value.get("displayName") or value.get("name") or json.dumps(value, ensure_ascii=False)
    return str(value)


def field_owner(fields: dict[str, Any], role: str) -> tuple[str, str]:
    for key, value in fields.items():
        if any(pattern.search(key) for pattern in ROLE_FIELD_PATTERNS[role]):
            text = normalize_text(value).strip()
            if text:
                return text, key
    return "", ""


def infer_owners(work_item: dict[str, Any]) -> dict[str, Any]:
    fields = work_item.get("fields") or {}
    product_owner, product_field = field_owner(fields, "product_owner")
    dev_owner, dev_field = field_owner(fields, "dev_owner")
    test_owner, test_field = field_owner(fields, "test_owner")

    weak_owner = work_item.get("assignedTo") or normalize_text(fields.get("System.AssignedTo"))
    return {
        "product_owner": product_owner or "",
        "dev_owner": dev_owner or weak_owner or "",
        "test_owner": test_owner or "",
        "evidence_fields": {
            "product_owner": product_field,
            "dev_owner": dev_field or ("System.AssignedTo" if weak_owner and not dev_field else ""),
            "test_owner": test_field,
        },
        "inferred": {
            "product_owner": not bool(product_owner),
            "dev_owner": not bool(dev_owner),
            "test_owner": not bool(test_owner),
        },
    }


def item_text(item: dict[str, Any]) -> str:
    fields = item.get("fields") or {}
    return " ".join(
        normalize_text(value)
        for value in [
            item.get("title"),
            item.get("project"),
            item.get("type"),
            item.get("assignedTo"),
            item.get("tags"),
            fields.get("Winning.Product.Name"),
            fields.get("System.Title"),
            fields.get("System.Description"),
        ]
    )


def matches_keywords(item: dict[str, Any], keywords: list[str]) -> bool:
    haystack = item_text(item).lower()
    return any(keyword.lower() in haystack for keyword in keywords)


def mapping_for_line(mapping: dict[str, Any], line: str) -> dict[str, Any]:
    candidates = mapping.get("lines", [])
    for entry in candidates:
        names = [entry.get("line", ""), *entry.get("keywords", [])]
        if any(line.lower() in name.lower() or name.lower() in line.lower() for name in names if name):
            return entry
    return {"line": line, "collection": mapping.get("mcp", {}).get("default_collection", "WINNING-6.0"), "projects": [], "keywords": [line]}


def sorted_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(items, key=lambda item: item.get("changedDate") or "", reverse=True)


def search_owner_fallback(client: McpClient, mapping: dict[str, Any], line: str, day: dt.date) -> dict[str, Any]:
    entry = mapping_for_line(mapping, line)
    keywords = entry.get("keywords") or [line]
    projects = entry.get("projects") or [None]
    collection = entry.get("collection") or mapping.get("mcp", {}).get("default_collection", "WINNING-6.0")
    windows = [
        {"label": "本周", "days": 7},
        {"label": "本月", "days": month_window_days(day)},
        {"label": "近三个月", "days": 90},
    ]

    client.call_tool("tfs_set_collection", {"name": collection})
    attempts: list[dict[str, Any]] = []
    for window in windows:
        collected: list[dict[str, Any]] = []
        for project in projects:
            args: dict[str, Any] = {"days": window["days"]}
            if project:
                args["project"] = project
            try:
                results = client.call_tool("tfs_get_recent_resolved", args)
            except TfsBridgeError as exc:
                attempts.append({"window": window["label"], "project": project, "error": str(exc)})
                continue
            if not isinstance(results, list):
                continue
            filtered = [item for item in results if matches_keywords(item, keywords)]
            collected.extend(filtered)
            attempts.append({"window": window["label"], "project": project, "count": len(filtered)})
        if collected:
            best = sorted_items(collected)[0]
            detail = client.call_tool("tfs_get_work_item", {"id": int(best["id"])})
            owners = infer_owners(detail if isinstance(detail, dict) else best)
            return {
                "line": entry.get("line", line),
                "collection": collection,
                "window": window["label"],
                "keywords": keywords,
                "work_item": detail,
                "owners": owners,
                "attempts": attempts,
            }

    search_hits: list[dict[str, Any]] = []
    for project in projects:
        for keyword in keywords[:4]:
            args = {"keyword": keyword}
            if project:
                args["project"] = project
            try:
                results = client.call_tool("tfs_search_work_items", args)
            except TfsBridgeError as exc:
                attempts.append({"window": "标题搜索", "project": project, "keyword": keyword, "error": str(exc)})
                continue
            if isinstance(results, list):
                search_hits.extend(results)
                attempts.append({"window": "标题搜索", "project": project, "keyword": keyword, "count": len(results)})
        if search_hits:
            break
    if search_hits:
        best = sorted_items(search_hits)[0]
        detail = client.call_tool("tfs_get_work_item", {"id": int(best["id"])})
        owners = infer_owners(detail if isinstance(detail, dict) else best)
        return {
            "line": entry.get("line", line),
            "collection": collection,
            "window": "标题搜索",
            "keywords": keywords,
            "work_item": detail,
            "owners": owners,
            "attempts": attempts,
        }

    return {
        "line": entry.get("line", line),
        "collection": collection,
        "window": "",
        "keywords": keywords,
        "work_item": None,
        "owners": {},
        "attempts": attempts,
    }


def cmd_doctor(args: argparse.Namespace) -> int:
    config = load_mcp_config(Path(args.mapping))
    client = with_client(config)
    try:
        tools = client.list_tools()
    finally:
        client.close()
    print_json(
        {
            "settings_path": config["settings_path"],
            "server_path": config["server_path"],
            "node": shutil.which("node"),
            "env": mask_env(config["env"]),
            "tool_count": len(tools),
            "tools": [tool.get("name") for tool in tools],
        }
    )
    return 0


def cmd_call(args: argparse.Namespace) -> int:
    config = load_mcp_config(Path(args.mapping))
    client = with_client(config)
    try:
        if args.collection:
            client.call_tool("tfs_set_collection", {"name": args.collection})
        result = client.call_tool(args.tool, json.loads(args.args))
    finally:
        client.close()
    print_json(result)
    return 0


def cmd_owner_fallback(args: argparse.Namespace) -> int:
    config = load_mcp_config(Path(args.mapping))
    client = with_client(config)
    try:
        result = search_owner_fallback(client, config["mapping"], args.line, target_date(args.target_date))
    finally:
        client.close()
    print_json(result)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mapping", default=str(DEFAULT_MAPPING), help="Path to tfs-mapping.json.")
    sub = parser.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="Check WinCode TFS MCP availability and list tools.")
    doctor.set_defaults(func=cmd_doctor)

    call = sub.add_parser("call", help="Call one TFS MCP tool.")
    call.add_argument("--tool", required=True)
    call.add_argument("--args", default="{}")
    call.add_argument("--collection")
    call.set_defaults(func=cmd_call)

    fallback = sub.add_parser("owner-fallback", help="Find owner evidence for one line using TFS fallback windows.")
    fallback.add_argument("--line", required=True)
    fallback.add_argument("--target-date")
    fallback.set_defaults(func=cmd_owner_fallback)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except (TfsBridgeError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        raise SystemExit(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
