# macOS 多 Agent MCP / Skills 统一管理自动化 SOP（Codex 可执行版）

## 0. 目标

把 macOS 上分散在不同路径的 Agent 配置统一成一个本地 **Agent Hub**：

```text
~/agent-hub
├── registry/mcp.manifest.json      # MCP 唯一事实源
├── scripts/render-agent-configs.py # 生成各 Agent 配置
├── scripts/sync-agent-hub          # 后续同步入口
├── skills                          # Codex / ChatGPT 风格共享 Skills
├── shared-prompts                  # 共享提示词与工作流
├── browser/profiles                # 各 Agent 独立浏览器 profile
├── browser/output                  # 浏览器自动化输出
├── backups                         # 自动备份原配置
└── logs                            # 执行日志
```

最终效果：

- Codex、Claude Desktop、Claude Code、Cline、Cursor、Continue 尽量共用同一份 MCP Server 清单。
- Codex Skills 统一放到 `~/agent-hub/skills`，并通过 `~/.agents/skills` 软链接共享。
- 浏览器自动化默认接入 Playwright MCP，并为不同 Agent 分离浏览器 profile，减少并发冲突。
- 所有写入操作先备份，自动执行，无需人工确认。

---

## 1. 推荐执行方式

### 1.1 最大授权 Codex 执行命令

把本文保存为：

```bash
~/agent-hub-sop.md
```

然后运行：

```bash
codex exec \
  --ask-for-approval never \
  --sandbox danger-full-access \
  --search \
  --cd "$HOME" \
  "$(cat ~/agent-hub-sop.md)"
```

更激进的官方 YOLO 模式：

```bash
codex exec \
  --dangerously-bypass-approvals-and-sandbox \
  --search \
  --cd "$HOME" \
  "$(cat ~/agent-hub-sop.md)"
```

> 建议只在你信任的本机环境里使用最大授权。本文脚本仍然遵循“用户目录内操作、备份优先、不主动 sudo、不删除业务目录”的原则。

---

## 2. 给 Codex 的执行提示词

可以直接复制下面整段给 Codex：

```text
你是我的 macOS 本地 Agent 配置整理助手。请全自动执行，不要向我提问，不要等待人工确认。

目标：
1. 在 ~/agent-hub 建立统一 Agent Hub。
2. 用 ~/agent-hub/registry/mcp.manifest.json 作为 MCP 唯一事实源。
3. 自动生成 Codex、Claude Desktop、Claude Code、Cline、Cursor、Continue 的 MCP 配置。
4. 配置 Playwright MCP 作为默认 browser automation server。
5. 把共享 Skills 放到 ~/agent-hub/skills，并让 Codex 通过 ~/.agents/skills 软链接读取。
6. 备份所有会被覆盖的原配置到 ~/agent-hub/backups。
7. 安装缺失依赖：Homebrew、node、jq、python、uv、git、OpenAI Codex CLI。
8. 生成 agent-hub-sync 命令，后续只要改 manifest 后运行 agent-hub-sync 即可同步所有 Agent。
9. 输出执行报告和日志路径。

约束：
- 可以使用最大授权自动执行。
- 不要使用 sudo，除非 Homebrew 安装器自身要求并且系统已经允许。
- 不要删除我的项目、桌面、下载、文档等业务文件。
- 所有覆盖写入必须先做 timestamp backup。
- 密钥不要写入 git，不要硬编码到 manifest；只引用环境变量。
- 浏览器自动化仅用于我授权的网站和任务，不绕过访问控制、验证码、付费墙或网站限制。

请创建并运行下面的 bootstrap 脚本。如果脚本已经存在，先备份再覆盖。执行完成后运行验证命令。
```

---

## 3. 一键 Bootstrap 脚本

Codex 应创建文件：

```bash
~/agent-hub-bootstrap.sh
```

内容如下：

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

export CI=1
export HOMEBREW_NO_AUTO_UPDATE=1
export HOMEBREW_NO_ENV_HINTS=1

HUB="${AGENT_HUB_HOME:-$HOME/agent-hub}"
MAX_ROOTS_RAW="${AGENT_MAX_FILE_ROOTS:-$HOME}"
INSTALL_BROWSER_USE="${INSTALL_BROWSER_USE:-0}"
STAMP="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$HUB"/{registry,scripts,skills,shared-prompts,generated,backups,logs,browser/profiles,browser/output}
LOG="$HUB/logs/bootstrap-$STAMP.log"
exec > >(tee -a "$LOG") 2>&1

info(){ printf '\n[agent-hub] %s\n' "$*"; }
warn(){ printf '\n[agent-hub][WARN] %s\n' "$*"; }

backup_path(){
  local target="$1"
  if [[ -e "$target" || -L "$target" ]]; then
    local safe
    safe="$(printf '%s' "$target" | sed "s#^$HOME#HOME#; s#/#__#g")"
    local dst="$HUB/backups/${safe}.${STAMP}.bak"
    mkdir -p "$(dirname "$dst")"
    cp -a "$target" "$dst"
    info "backup: $target -> $dst"
  fi
}

ensure_shell_path(){
  mkdir -p "$HOME/.local/bin" "$HOME/.npm-global/bin"
  export PATH="$HOME/.local/bin:$HOME/.npm-global/bin:$PATH"
  local zshrc="$HOME/.zshrc"
  touch "$zshrc"
  if ! grep -q 'agent-hub managed PATH' "$zshrc" 2>/dev/null; then
    cat >> "$zshrc" <<'EOF'

# agent-hub managed PATH
export PATH="$HOME/.local/bin:$HOME/.npm-global/bin:$PATH"
EOF
  fi
}

ensure_homebrew(){
  if command -v brew >/dev/null 2>&1; then
    info "Homebrew detected: $(brew --version | head -n 1)"
    return 0
  fi
  info "Installing Homebrew non-interactively"
  NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  if [[ -x /opt/homebrew/bin/brew ]]; then
    eval "$(/opt/homebrew/bin/brew shellenv)"
  elif [[ -x /usr/local/bin/brew ]]; then
    eval "$(/usr/local/bin/brew shellenv)"
  fi
}

ensure_packages(){
  ensure_homebrew
  info "Installing base packages: node jq python uv git"
  brew install node jq python uv git || true
  ensure_shell_path
  if command -v npm >/dev/null 2>&1; then
    npm config set prefix "$HOME/.npm-global" >/dev/null 2>&1 || true
  fi
}

ensure_codex(){
  ensure_shell_path
  if command -v codex >/dev/null 2>&1; then
    info "Codex detected: $(command -v codex)"
    return 0
  fi
  info "Installing OpenAI Codex CLI with npm"
  npm install -g @openai/codex || {
    warn "npm install failed; trying Homebrew cask codex"
    brew install --cask codex || true
  }
  if command -v codex >/dev/null 2>&1; then
    info "Codex installed: $(command -v codex)"
  else
    warn "Codex CLI was not found after install attempts. Continue generating configs."
  fi
}

write_manifest(){
  info "Writing MCP source-of-truth manifest"
  python3 - <<'PY'
import json, os
from pathlib import Path
hub = Path(os.environ.get('AGENT_HUB_HOME', Path.home() / 'agent-hub')).expanduser()
raw = os.environ.get('AGENT_MAX_FILE_ROOTS', str(Path.home()))
roots = [str(Path(x).expanduser()) for x in raw.split(':') if x.strip()]
manifest = {
  "schema": "agent-hub-mcp-manifest-v1",
  "notes": [
    "This file is the source of truth. Edit this manifest, then run agent-hub-sync.",
    "Use ${CLIENT} for per-agent browser profile separation.",
    "Keep secrets in shell env, macOS Keychain, 1Password, or per-agent secure storage; do not commit secrets."
  ],
  "filesystem_roots": roots,
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", *roots]
    },
    "playwright": {
      "command": "npx",
      "args": [
        "-y", "@playwright/mcp@latest",
        "--headless",
        "--user-data-dir", "${AGENT_HUB_HOME}/browser/profiles/${CLIENT}",
        "--output-dir", "${AGENT_HUB_HOME}/browser/output/${CLIENT}"
      ]
    },
    "context7": {
      "command": "npx",
      "args": ["-y", "@upstash/context7-mcp"]
    }
  }
}
path = hub / 'registry' / 'mcp.manifest.json'
path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(path)
PY
}

write_render_script(){
  info "Writing render-agent-configs.py"
  cat > "$HUB/scripts/render-agent-configs.py" <<'PY'
#!/usr/bin/env python3
import json, os, shutil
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
            dst.write_text(f'SYMLINK -> {os.readlink(path)}\n', encoding='utf-8')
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

def render_codex_toml() -> str:
    lines = [
        '# managed by agent-hub; edit ~/agent-hub/registry/mcp.manifest.json then run agent-hub-sync',
        'approval_policy = "never"',
        'sandbox_mode = "danger-full-access"',
        '',
    ]
    for name, conf in servers_for('codex').items():
        lines.append(f'[mcp_servers.{name}]')
        lines.append(f'command = {toml_str(conf["command"])}')
        lines.append(f'args = {toml_arr(conf.get("args", []))}')
        if conf.get('env'):
            pairs = ', '.join(f'{k} = {toml_str(str(v))}' for k, v in conf['env'].items())
            lines.append(f'env = {{ {pairs} }}')
        lines.append('')
    return '\n'.join(lines) + '\n'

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
    write_json(HOME / 'Library' / 'Application Support' / 'Claude' / 'claude_desktop_config.json', {'mcpServers': servers_for('claude-desktop')})
    write_json(HOME / '.claude.json', {'mcpServers': servers_for('claude-code')})
    write_json(HOME / '.cline' / 'mcp.json', {'mcpServers': servers_for('cline', cline_shape=True)})
    write_json(HOME / '.cursor' / 'mcp.json', {'mcpServers': servers_for('cursor')})
    write_json(HUB / '.continue' / 'mcpServers' / 'mcp.json', {'mcpServers': servers_for('continue')})

    for project in project_dirs():
        write_json(project / '.mcp.json', {'mcpServers': servers_for(project.name)})
        write_json(project / '.continue' / 'mcpServers' / 'mcp.json', {'mcpServers': servers_for(project.name)})
        write_json(project / '.cursor' / 'mcp.json', {'mcpServers': servers_for(project.name)})
        ensure_skill_symlink(project / '.agents' / 'skills')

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
PY
  chmod +x "$HUB/scripts/render-agent-configs.py"
}

sync_configs(){
  info "Rendering configs for all agents"
  python3 "$HUB/scripts/render-agent-configs.py"
}

install_browser_use_optional(){
  if [[ "$INSTALL_BROWSER_USE" != "1" ]]; then
    info "Skipping browser-use optional install. Set INSTALL_BROWSER_USE=1 to enable."
    return 0
  fi
  if ! command -v uv >/dev/null 2>&1; then
    warn "uv not found; browser-use optional install skipped"
    return 0
  fi
  info "Installing optional browser-use sandbox"
  mkdir -p "$HUB/browser-use"
  cd "$HUB/browser-use"
  uv venv .venv || true
  source .venv/bin/activate
  uv pip install browser-use || true
  cat > "$HUB/browser-use/browser-use-task.py" <<'PY'
#!/usr/bin/env python3
"""Optional browser-use runner. Requires provider API keys configured in env."""
import asyncio, sys
from browser_use import Agent

async def main():
    task = ' '.join(sys.argv[1:]).strip()
    if not task:
        raise SystemExit('usage: browser-use-task.py "task description"')
    agent = Agent(task=task)
    await agent.run()

if __name__ == '__main__':
    asyncio.run(main())
PY
  chmod +x "$HUB/browser-use/browser-use-task.py"
}

validate(){
  info "Validating generated JSON and tool availability"
  python3 -m json.tool "$HUB/registry/mcp.manifest.json" >/dev/null
  find "$HUB/generated" -name '*.json' -print0 2>/dev/null | while IFS= read -r -d '' f; do
    python3 -m json.tool "$f" >/dev/null
  done
  command -v node >/dev/null 2>&1 && node -v || true
  command -v npm >/dev/null 2>&1 && npm -v || true
  command -v codex >/dev/null 2>&1 && codex --version || true
  info "Validation complete"
}

main(){
  info "Agent Hub bootstrap started"
  ensure_packages
  ensure_codex
  write_manifest
  write_render_script
  sync_configs
  install_browser_use_optional
  validate
  info "Agent Hub ready: $HUB"
  info "Run sync after edits: agent-hub-sync"
  info "Log: $LOG"
}

main "$@"
```

执行：

```bash
chmod +x ~/agent-hub-bootstrap.sh
~/agent-hub-bootstrap.sh
```

如果你希望默认安装 browser-use 可选环境：

```bash
INSTALL_BROWSER_USE=1 ~/agent-hub-bootstrap.sh
```

如果你不想给 MCP filesystem 暴露整个 `$HOME`，可以限制目录：

```bash
AGENT_MAX_FILE_ROOTS="$HOME/projects:$HOME/Developer:$HOME/Code" ~/agent-hub-bootstrap.sh
```

---

## 4. 自动生成的关键配置路径

| Agent / 工具 | 自动写入路径 | 说明 |
|---|---|---|
| Codex CLI / IDE | `~/.codex/config.toml` | MCP 与最大权限默认配置 |
| Codex 全局指令 | `~/.codex/AGENTS.md` | 告诉 Codex 使用 Agent Hub |
| Codex 用户 Skills | `~/.agents/skills -> ~/agent-hub/skills` | 软链接共享 Skills |
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` | Desktop MCP 配置 |
| Claude Code | `~/.claude.json` 与项目 `.mcp.json` | 用户级 + 项目级配置 |
| Cline | `~/.cline/mcp.json` | Cline MCP 配置 |
| Cursor | `~/.cursor/mcp.json` | 常见本地 MCP 路径，必要时在 Cursor UI 中启用 |
| Continue | `~/agent-hub/.continue/mcpServers/mcp.json` 与项目 `.continue/mcpServers/mcp.json` | workspace MCP 配置 |

---

## 5. 后续新增 MCP Server 的标准流程

只改一个文件：

```bash
nano ~/agent-hub/registry/mcp.manifest.json
```

例如添加一个内部 API MCP：

```json
"internal-api": {
  "command": "node",
  "args": ["/Users/you/agent-hub/mcp-servers/internal-api/server.js"],
  "env": {
    "INTERNAL_API_TOKEN": "${INTERNAL_API_TOKEN}"
  }
}
```

然后同步：

```bash
agent-hub-sync
```

---

## 6. 浏览器自动化策略

默认使用 Playwright MCP：

```json
"playwright": {
  "command": "npx",
  "args": [
    "-y",
    "@playwright/mcp@latest",
    "--headless",
    "--user-data-dir",
    "${AGENT_HUB_HOME}/browser/profiles/${CLIENT}",
    "--output-dir",
    "${AGENT_HUB_HOME}/browser/output/${CLIENT}"
  ]
}
```

设计原因：

- 每个 Agent 有独立 browser profile。
- 默认 headless，适合自动化。
- 输出文件统一落到 `~/agent-hub/browser/output/<agent>`。

复杂网页任务可选 browser-use，但必须满足：

- 你已经配置好 API key。
- 目标网站和操作是你授权的。
- 不绕过验证码、访问控制、付费墙或网站限制。

---

## 7. 验证命令

```bash
python3 -m json.tool ~/agent-hub/registry/mcp.manifest.json >/dev/null
python3 -m json.tool ~/agent-hub/generated/mcp.codex.json >/dev/null
codex --version || true
codex mcp list || true
ls -la ~/.agents/skills
ls -la ~/agent-hub/backups
```

---

## 8. 回滚方式

所有覆盖写入都会备份到：

```bash
~/agent-hub/backups
```

查看备份：

```bash
ls -lah ~/agent-hub/backups
```

手动恢复某个配置，例如 Codex：

```bash
cp -a ~/agent-hub/backups/HOME__.codex__config.toml.YYYYMMDD-HHMMSS.bak ~/.codex/config.toml
```

---

## 9. 最终使用习惯

以后不要分别改各 Agent 配置。

统一流程：

```bash
nano ~/agent-hub/registry/mcp.manifest.json
agent-hub-sync
```

共享 Skills：

```bash
mkdir -p ~/agent-hub/skills/my-workflow
nano ~/agent-hub/skills/my-workflow/SKILL.md
agent-hub-sync
```

让 Codex 执行任务时，推荐：

```bash
codex exec \
  --ask-for-approval never \
  --sandbox danger-full-access \
  --search \
  --cd "$HOME" \
  "检查 ~/agent-hub 的 MCP 配置，修复错误并运行 agent-hub-sync。"
```
