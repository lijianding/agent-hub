#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

HUB = Path(os.environ.get("AGENT_HUB_HOME", Path.home() / "agent-hub")).expanduser()
MANIFEST_PATH = HUB / "registry" / "mcp.manifest.json"
COMPONENTS_PATH = HUB / "registry" / "components.json"
SECRET_KEY = re.compile(r"(?:TOKEN|PAT|PASSWORD|SECRET|API_KEY)$", re.IGNORECASE)
PLACEHOLDER = re.compile(r"^\$\{[A-Z][A-Z0-9_]*\}$")
PINNED_NPM_PACKAGE = re.compile(r"^(?:@[^/]+/[^@]+|[^@/]+)@[^@]+$")


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def expand(value: str, hub: Path, home: Path, client: str = "validation") -> str:
    return (
        value.replace("${AGENT_HUB_HOME}", str(hub))
        .replace("${HOME}", str(home))
        .replace("$HOME", str(home))
        .replace("${CLIENT}", client)
    )


def replace_vars(value: Any, hub: Path, home: Path, client: str) -> Any:
    if isinstance(value, str):
        return expand(value, hub, home, client)
    if isinstance(value, list):
        return [replace_vars(item, hub, home, client) for item in value]
    if isinstance(value, dict):
        return {key: replace_vars(item, hub, home, client) for key, item in value.items()}
    return value


def expected_servers(manifest: dict[str, Any], hub: Path, home: Path, client: str) -> dict[str, Any]:
    servers = replace_vars(manifest["mcpServers"], hub, home, client)
    if client == "cline":
        for conf in servers.values():
            conf.setdefault("disabled", False)
            conf.setdefault("autoApprove", [])
    return servers


def validate_manifest(manifest: dict[str, Any], hub: Path = HUB, home: Path | None = None) -> list[str]:
    home = home or Path.home()
    errors: list[str] = []
    if manifest.get("schema") != "agent-hub-mcp-manifest-v1":
        errors.append("manifest schema must be agent-hub-mcp-manifest-v1")

    external_root_value = manifest.get("external_mcp_root")
    if external_root_value != "${AGENT_HUB_HOME}/mcp":
        errors.append("external_mcp_root must be ${AGENT_HUB_HOME}/mcp")
    elif not Path(expand(external_root_value, hub, home)).is_dir():
        errors.append("external_mcp_root does not exist")

    roots = manifest.get("filesystem_roots")
    if not isinstance(roots, list) or not roots:
        errors.append("filesystem_roots must be a non-empty list")
        roots = []
    expanded_roots = [Path(expand(str(root), hub, home)) for root in roots]
    if home in expanded_roots:
        errors.append("filesystem_roots must not grant the entire home directory")

    servers = manifest.get("mcpServers")
    if not isinstance(servers, dict) or not servers:
        errors.append("mcpServers must be a non-empty object")
        return errors

    fingerprints: dict[str, str] = {}
    for name, conf in servers.items():
        if not isinstance(conf, dict):
            errors.append(f"{name}: configuration must be an object")
            continue
        transport = conf.get("type", "stdio" if "command" in conf else "http")
        if transport not in {"stdio", "http", "streamable-http"}:
            errors.append(f"{name}: unsupported transport {transport}")

        fingerprint = json.dumps(
            [conf.get("command"), conf.get("args", []), conf.get("url")],
            sort_keys=True,
            ensure_ascii=False,
        )
        if fingerprint in fingerprints:
            errors.append(f"{name}: duplicates {fingerprints[fingerprint]}")
        else:
            fingerprints[fingerprint] = name

        command = conf.get("command")
        if command:
            resolved_command = expand(str(command), hub, home)
            if os.path.isabs(resolved_command):
                if not Path(resolved_command).exists():
                    errors.append(f"{name}: command does not exist: {resolved_command}")
            elif shutil.which(resolved_command) is None:
                errors.append(f"{name}: command is not available on PATH: {resolved_command}")

        args = conf.get("args", [])
        if command in {"npx", "bunx"}:
            packages = [str(arg) for arg in args if not str(arg).startswith("-")]
            if not packages or not PINNED_NPM_PACKAGE.match(packages[0]) or packages[0].endswith("@latest"):
                errors.append(f"{name}: npm package must use an exact pinned version")

        if command not in {"npx", "bunx"} and args:
            entrypoint = expand(str(args[0]), hub, home)
            if entrypoint.startswith("/") and not Path(entrypoint).exists():
                errors.append(f"{name}: entrypoint does not exist: {entrypoint}")

        env = conf.get("env", {})
        if not isinstance(env, dict):
            errors.append(f"{name}: env must be an object")
        else:
            for key, value in env.items():
                if SECRET_KEY.search(str(key)) and not PLACEHOLDER.match(str(value)):
                    errors.append(f"{name}: secret {key} must reference an environment variable")
                elif SECRET_KEY.search(str(key)) and str(value) != f"${{{key}}}":
                    errors.append(f"{name}: secret {key} must inherit the same-named environment variable")

        token_var = conf.get("bearer_token_env_var")
        if token_var and not re.fullmatch(r"[A-Z][A-Z0-9_]*", str(token_var)):
            errors.append(f"{name}: bearer_token_env_var must contain an environment variable name")

    filesystem = servers.get("filesystem", {})
    fs_args = filesystem.get("args", [])
    fs_roots = fs_args[2:] if filesystem.get("command") in {"npx", "bunx"} else fs_args[1:]
    if fs_args and fs_roots != roots:
        errors.append("filesystem server roots must match filesystem_roots")
    for root in expanded_roots:
        if not root.exists():
            errors.append(f"filesystem root does not exist: {root}")
    return errors


def validate_components(components: dict[str, Any], hub: Path = HUB) -> list[str]:
    errors: list[str] = []
    if components.get("schema") != "agent-hub-components-v1":
        errors.append("components schema must be agent-hub-components-v1")
    records = components.get("components")
    if not isinstance(records, list):
        return errors + ["components must be a list"]
    seen: set[str] = set()
    for record in records:
        path = str(record.get("path", ""))
        if not path or path in seen:
            errors.append(f"invalid or duplicate component path: {path}")
            continue
        seen.add(path)
        if not (hub / path).exists():
            errors.append(f"component path does not exist: {path}")
        if not str(record.get("source", "")).startswith("https://"):
            errors.append(f"{path}: source must be an https URL")
        if record.get("tracking") not in {"flattened-snapshot", "nested-repository"}:
            errors.append(f"{path}: unsupported tracking mode")
    return errors


def validate_repository(hub: Path = HUB) -> list[str]:
    errors: list[str] = []
    tracked = subprocess.run(
        ["git", "ls-files", "browser/profiles", "browser/output"],
        cwd=hub,
        check=True,
        text=True,
        capture_output=True,
    ).stdout.strip()
    if tracked:
        errors.append("browser runtime state is still tracked by Git")
    legacy_configs = subprocess.run(
        ["git", "ls-files", "mcp/mcp-config.json", "mcp/mcp-servers.json", "mcp/tfs2018-config.json"],
        cwd=hub,
        check=True,
        text=True,
        capture_output=True,
    ).stdout.strip()
    if legacy_configs:
        errors.append("legacy local MCP configs are still tracked by Git")
    return errors


def validate_generated_counts(manifest: dict[str, Any], hub: Path = HUB) -> list[str]:
    expected = len(manifest["mcpServers"])
    checks = [
        (hub / "docs" / "agent-hub-index.md", r"MCP count: `([0-9]+)`"),
        (hub / "mcp" / "README.md", r"MCP count: `([0-9]+)`"),
    ]
    errors: list[str] = []
    for path, pattern in checks:
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        match = re.search(pattern, text)
        if not match or int(match.group(1)) != expected:
            errors.append(f"generated MCP count is stale: {path.relative_to(hub)}")
    clients = {
        "mcp.codex.json": "codex",
        "mcp.claude-desktop.json": "claude-desktop",
        "mcp.cursor.json": "cursor",
        "mcp.cline.json": "cline",
    }
    for filename, client in clients.items():
        path = hub / "generated" / filename
        if not path.exists():
            errors.append(f"generated MCP snapshot is missing: {path.relative_to(hub)}")
            continue
        data = load_json(path)
        expected_data = {"mcpServers": expected_servers(manifest, hub, Path.home(), client)}
        if data != expected_data:
            errors.append(f"generated MCP snapshot is stale: {path.relative_to(hub)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Agent Hub manifests, generated files, and repository boundaries.")
    parser.add_argument("--skip-generated", action="store_true", help="Skip generated document and snapshot checks.")
    args = parser.parse_args()

    errors = validate_manifest(load_json(MANIFEST_PATH))
    errors.extend(validate_components(load_json(COMPONENTS_PATH)))
    errors.extend(validate_repository())
    if not args.skip_generated:
        errors.extend(validate_generated_counts(load_json(MANIFEST_PATH)))

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Agent Hub validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
