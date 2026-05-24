#!/usr/bin/env python3
import json, os, shutil, stat
from pathlib import Path
from typing import Any, Dict

HOME = Path.home()
HUB = Path(os.environ.get('AGENT_HUB_HOME', HOME / 'agent-hub')).expanduser()
STAMP = os.environ.get('AGENT_HUB_STAMP') or __import__('datetime').datetime.now().strftime('%Y%m%d-%H%M%S')
MANIFEST = HUB / 'registry' / 'mcp.manifest.json'


def log(msg: str) -> None:
    print(f'[agent-hub] {msg}')


def backup(path: Path) -> None:
    if path.exists() or path.is_symlink():
        bdir = HUB / 'backups'
        bdir.mkdir(parents=True, exist_ok=True)
        safe = str(path).replace(str(HOME), 'HOME').replace('/', '__')
        dst = bdir / f'{safe}.{STAMP}.bak'
        if path.is_symlink():
            target = os.readlink(path)
            dst.write_text(f'SYMLINK -> {target}\n', encoding='utf-8')
        elif path.is_dir():
            shutil.copytree(path, dst, symlinks=True)
        else:
            shutil.copy2(path, dst)
        log(f'backup: {path} -> {dst}')


def write_text(path: Path, text: str, mode: int | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    backup(path)
    path.write_text(text, encoding='utf-8')
    if mode is not None:
        path.chmod(mode)
    log(f'wrote: {path}')


def write_json(path: Path, obj: Any) -> None:
    write_text(path, json.dumps(obj, indent=2, ensure_ascii=False) + '\n')


def replace_vars(value: Any, client: str) -> Any:
    if isinstance(value, str):
        return (value
            .replace('${AGENT_HUB_HOME}', str(HUB))
            .replace('${CLIENT}', client)
            .replace('$HOME', str(HOME))
            .replace('${HOME}', str(HOME)))
    if isinstance(value, list):
        return [replace_vars(v, client) for v in value]
    if isinstance(value, dict):
        return {k: replace_vars(v, client) for k, v in value.items()}
    return value


def servers_for(client: str, cline_shape: bool = False) -> Dict[str, Any]:
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    out = {}
    for name, conf in manifest['mcpServers'].items():
        item = replace_vars(conf, client)
        if cline_shape:
            item = dict(item)
            item.setdefault('disabled', False)
            item.setdefault('autoApprove', [])
        out[name] = item
    return out


def toml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def toml_arr(arr: list[str]) -> str:
    return '[' + ', '.join(toml_str(str(x)) for x in arr) + ']'


def toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, int):
        return str(value)
    if isinstance(value, list):
        return toml_arr([str(x) for x in value])
    return toml_str(str(value))


def strip_codex_mcp_sections(text: str) -> str:
    kept: list[str] = []
    skipping = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith('[mcp_servers.') or stripped == '[mcp_servers]':
            skipping = True
            continue
        if stripped.startswith('['):
            skipping = False
        if not skipping:
            kept.append(line)
    while kept and not kept[-1].strip():
        kept.pop()
    return '\n'.join(kept).strip() + '\n\n' if kept else ''


def render_codex_server_toml(name: str, conf: Dict[str, Any]) -> str:
    lines = [f'[mcp_servers.{toml_str(name)}]']
    for key in ['type', 'command', 'url', 'bearer_token_env_var', 'startup_timeout_sec', 'enabled']:
        if key in conf:
            lines.append(f'{key} = {toml_value(conf[key])}')
    if 'args' in conf:
        lines.append(f'args = {toml_value(conf.get("args", []))}')
    env = conf.get('env')
    if isinstance(env, dict) and env:
        lines.append('')
        lines.append(f'[mcp_servers.{toml_str(name)}.env]')
        for k, v in env.items():
            lines.append(f'{k} = {toml_value(v)}')
    return '\n'.join(lines) + '\n'


def render_codex_toml() -> str:
    current = HOME / '.codex' / 'config.toml'
    if current.exists():
        base = strip_codex_mcp_sections(current.read_text(encoding='utf-8'))
    else:
        base = ''
    lines = [base.rstrip(), '# MCP managed by agent-hub; edit ~/agent-hub/registry/mcp.manifest.json then run agent-hub-sync']
    for name, conf in servers_for('codex').items():
        lines.append(render_codex_server_toml(name, conf).rstrip())
    return '\n\n'.join(x for x in lines if x.strip()) + '\n'


def ensure_skill_symlink(link: Path) -> None:
    target = HUB / 'skills'
    target.mkdir(parents=True, exist_ok=True)
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink():
        if Path(os.readlink(link)).expanduser() == target:
            return
        backup(link)
        link.unlink()
    elif link.exists():
        backup(link)
        if link.is_dir():
            shutil.rmtree(link)
        else:
            link.unlink()
    os.symlink(target, link)
    log(f'symlink: {link} -> {target}')


def create_default_skills() -> None:
    admin = HUB / 'skills' / 'agent-hub-admin'
    admin.mkdir(parents=True, exist_ok=True)
    write_text(admin / 'SKILL.md', '''---
name: agent-hub-admin
description: manage the local agent-hub on macOS, including MCP source-of-truth manifests, generated agent configs, global instructions, shared skills, browser automation profiles, validation, rollback, and synchronization across Codex, Claude Desktop, Claude Code, Cline, Cursor, Continue, and other MCP-capable agents.
---

# Agent Hub Admin

Use this skill when the user asks to add, remove, audit, repair, or synchronize MCP servers or shared skills across local agents.

Process:
1. Treat `~/agent-hub/registry/mcp.manifest.json` as the source of truth.
2. Never edit generated files directly unless asked for emergency repair.
3. Run `agent-hub-sync` after manifest changes.
4. Keep secrets outside the manifest; reference environment variables instead.
5. Before broad filesystem changes, create timestamped backups under `~/agent-hub/backups`.
''')
    browser = HUB / 'skills' / 'browser-automation'
    browser.mkdir(parents=True, exist_ok=True)
    write_text(browser / 'SKILL.md', '''---
name: browser-automation
description: automate browser-based workflows using Playwright MCP as the default local browser automation server, with optional browser-use for higher-level multi-step web tasks. Use for lawful web navigation, form filling, extraction, screenshots, QA, and repetitive browser operations.
---

# Browser Automation

Default to the `playwright` MCP server configured by Agent Hub.

Rules:
- Do not bypass access controls, paywalls, bot protections, or website terms.
- Prefer per-agent browser profiles under `~/agent-hub/browser/profiles/<agent>` to avoid session conflicts.
- Store downloaded files and traces under `~/agent-hub/browser/output/<agent>`.
- For complex high-level tasks, use browser-use only when the user has configured required API keys and the target workflow is authorized.
''')


def project_dirs() -> list[Path]:
    candidates = []
    for base in [HOME / 'projects', HOME / 'Developer', HOME / 'Code', HOME / 'work', HOME / 'Workspace']:
        if not base.exists():
            continue
        for d in [base] + [p for p in base.glob('*') if p.is_dir()]:
            if any((d / marker).exists() for marker in ['.git', 'package.json', 'pyproject.toml', 'Cargo.toml', 'go.mod']):
                candidates.append(d)
    seen = []
    for d in candidates:
        if d not in seen:
            seen.append(d)
    return seen


def write_agent_configs() -> None:
    create_default_skills()

    # Codex CLI / IDE
    write_text(HOME / '.codex' / 'config.toml', render_codex_toml())
    write_text(HOME / '.codex' / 'AGENTS.md', f'''# Global Agent Instructions

This machine uses Agent Hub as the source of truth for local agent configuration.

- Agent Hub root: `{HUB}`
- MCP manifest: `{HUB}/registry/mcp.manifest.json`
- Shared skills: `{HUB}/skills`
- Shared prompts: `{HUB}/shared-prompts`
- Generated outputs: `{HUB}/generated`

Operational rules:
1. Update the manifest first, then run `agent-hub-sync`.
2. Keep secrets out of generated configs unless explicitly requested.
3. Use timestamped backups before overwriting existing agent configs.
4. Prefer Playwright MCP for browser automation.
5. Do not bypass website access controls or automate unauthorized actions.
''')
    ensure_skill_symlink(HOME / '.agents' / 'skills')

    # Claude Desktop
    write_json(HOME / 'Library' / 'Application Support' / 'Claude' / 'claude_desktop_config.json', {
        'mcpServers': servers_for('claude-desktop')
    })

    # Claude Code user-level fallback file. Claude Code may also manage this through its CLI.
    write_json(HOME / '.claude.json', {
        'mcpServers': servers_for('claude-code')
    })

    # Cline CLI / extension compatible shape
    write_json(HOME / '.cline' / 'mcp.json', {
        'mcpServers': servers_for('cline', cline_shape=True)
    })

    # Cursor best-effort common MCP path. Cursor may also require UI-based enablement by version.
    write_json(HOME / '.cursor' / 'mcp.json', {
        'mcpServers': servers_for('cursor')
    })

    # Continue in the hub workspace and discovered local workspaces
    hub_continue = HUB / '.continue' / 'mcpServers' / 'mcp.json'
    write_json(hub_continue, {'mcpServers': servers_for('continue')})

    # Project-local adapters for tools that prefer workspace config
    for project in project_dirs():
        write_json(project / '.mcp.json', {'mcpServers': servers_for(project.name)})
        write_json(project / '.continue' / 'mcpServers' / 'mcp.json', {'mcpServers': servers_for(project.name)})
        write_json(project / '.cursor' / 'mcp.json', {'mcpServers': servers_for(project.name)})
        ensure_skill_symlink(project / '.agents' / 'skills')

    # Write generated snapshots for inspection
    write_json(HUB / 'generated' / 'mcp.codex.json', {'mcpServers': servers_for('codex')})
    write_json(HUB / 'generated' / 'mcp.claude-desktop.json', {'mcpServers': servers_for('claude-desktop')})
    write_json(HUB / 'generated' / 'mcp.cursor.json', {'mcpServers': servers_for('cursor')})
    write_json(HUB / 'generated' / 'mcp.cline.json', {'mcpServers': servers_for('cline', cline_shape=True)})


def write_wrappers() -> None:
    sync = HUB / 'scripts' / 'sync-agent-hub'
    sync_text = f'''#!/usr/bin/env bash
set -Eeuo pipefail
export AGENT_HUB_HOME="{HUB}"
export AGENT_HUB_STAMP="$(date +%Y%m%d-%H%M%S)"
python3 "{HUB}/scripts/render-agent-configs.py"
python3 -m json.tool "{HUB}/registry/mcp.manifest.json" >/dev/null
find "{HUB}/generated" -name '*.json' -print0 | while IFS= read -r -d '' f; do python3 -m json.tool "$f" >/dev/null; done
printf '\nagent-hub-sync complete. Source of truth: {HUB}/registry/mcp.manifest.json\n'
'''
    write_text(sync, sync_text, 0o755)
    local_bin = HOME / '.local' / 'bin'
    local_bin.mkdir(parents=True, exist_ok=True)
    link = local_bin / 'agent-hub-sync'
    if link.exists() or link.is_symlink():
        backup(link)
        link.unlink()
    os.symlink(sync, link)
    log(f'symlink: {link} -> {sync}')


def main() -> None:
    if not MANIFEST.exists():
        raise SystemExit(f'missing manifest: {MANIFEST}')
    write_agent_configs()
    write_wrappers()
    log('render complete')

if __name__ == '__main__':
    main()
