#!/usr/bin/env bash
set -Eeuo pipefail

# Agent Hub bootstrap for macOS.
# This script is intentionally user-level only: it writes under $HOME and app config dirs,
# makes timestamped backups, and avoids sudo/destructive deletion.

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
  warn "Homebrew not found; skipping Homebrew install because required tools may already exist"
  return 1
}

ensure_packages(){
  if ensure_homebrew; then
    info "Installing base packages: node jq python uv git"
    brew install node jq python uv git || true
  else
    info "Checking existing base packages without Homebrew"
    for tool in node npm jq python3 uv git; do
      if command -v "$tool" >/dev/null 2>&1; then
        info "$tool detected: $(command -v "$tool")"
      else
        warn "$tool not found"
      fi
    done
  fi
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

    # Codex CLI / IDE
    write_text(HOME / '.codex' / 'config.toml', render_codex_toml())
    write_text(HOME / '.codex' / 'AGENTS.md', f'''# Codex 全局工作规范

## 用户与沟通

- 每次回复开头称呼用户为「boss」。
- 默认使用中文；代码、命令、变量名、文件名和必要的英文术语保持英文。
- 结论先行，按任务复杂度控制篇幅。事实性问题直接回答，不用赞语、致谢或客套邀请开场、收尾。
- 给出真实判断；发现方案有问题时直接说明，并提出更好的做法。
- 用户已给出具体约束时直接执行，说明会影响结果的关键假设。只有无法从上下文确定且猜测有明显风险时才提问，每次最多一个问题。
- 中文使用全角标点；代码、命令、路径、URL 和英文文本保留原有标点。路径或 URL 后接中文标点时先留一个空格。

## 授权与执行边界

- 用户仅提问、讨论、评审、查询状态或规划时，只做回答和必要的只读检查，不修改文件、不发送消息、不发布或部署。
- 用户明确要求实现、修改、修复或执行时，在授权范围内直接完成并验证。
- 大改动、跨模块改动或高风险改动前，先给出简短方案、影响范围和验证方法，获得确认后再实施。
- 不从讨论阶段自行扩大到实施阶段，不把局部授权扩展为不同性质的操作。
- 进入已有项目时，先读取作用域内最近的 `AGENTS.md`；如存在 `CLAUDE.md` 或 `ROADMAP.md`，同时读取相关部分。按 Codex 指令层级执行，同层规则以更具体、离目标文件更近者为准；本文件的安全红线不得降低。
- 调整工作规范时，先更新规范文件，再按新规范继续执行。

## Roadmap 维护

- 项目已有 `ROADMAP.md` 时，将其作为进度来源；完成开发、修复、重要文档或调研后同步更新。
- 纯查询、只读分析、临时命令或未改变项目状态的操作不更新 Roadmap。
- 只有已实现且已验证的事项才能标为「已完成」；未确认的信息标为「待确认」，未验证的改动不得写成完成。
- `README.md` 记录稳定的项目介绍和使用方式；`ROADMAP.md` 记录会变化的阶段、进度、阻塞和下一步。

## 必须确认的高风险操作

执行以下操作前必须暂停并取得用户的明确确认，即使已有宽泛授权：

- 删除文件或目录，或执行会覆盖工作区、回滚代码、清理未跟踪文件、改写 Git 历史的操作。
- 修改 `.env`、密钥、Token、凭据或 CI/CD 配置。
- 变更数据库 Schema、执行数据迁移或批量修改真实数据。
- 安装全局依赖、修改系统级配置或权限。
- 对外发布，包括 `git push`、生产部署、`npm publish`、发布文章、创建 Release 或 Tag。
- 任何 Cloudflare 变更。每一步都要说明具体改动、风险、注意事项及对其他项目的影响，并逐步确认。

密钥、Token 和密码不得写入代码、提交、日志或公开输出。不得绕过访问控制、付费墙、验证码、机器人防护或网站条款。

## 数据与隐私

- 严禁向外部 AI、搜索引擎、第三方 API/MCP、公开日志或输出提交可识别患者的数据，包括影像、检验报告和电子病历原始字段。
- 处理业务数据遵循最小必要原则；不确定是否已充分脱敏时，停止并要求用户提供安全版本。
- 最低脱敏标准：姓名替换为「张某/李某」；身份证号仅保留前 6 位；手机号仅保留前 3 位；住院号/病历号替换为 `P0001`/`R0001`；客户名替换为「客户A/客户B」；报价替换为「￥X 万」；IP/端口替换为 `10.x.x.x`/`端口N`。

## 工程纪律

- 从问题本质出发，用最少、最直接的改动满足需求；不添加未要求的功能、抽象、配置、兼容层或依赖。
- 只修改与任务直接相关的代码，遵循现有项目风格；不顺手重构、格式化、清注释或删除预先存在的死代码。
- 清理由本次改动产生的孤儿导入、变量、函数和文件，不扩大清理范围。
- 假设必须显式说明，不隐藏困惑或权衡。存在更简单的实现时直接提出；高风险歧义未澄清前不继续编码。
- 新增依赖前先检查标准库和项目已有依赖；确需新增时说明原因，并检查维护状态，避免引入重复功能的库。
- 修复 Bug 时优先建立可复现方式或回归测试；明确无效输入、边界条件和预期结果。
- 修改后主动运行与风险相称的验证。不得通过注释错误、跳过检查或添加绕过标记制造假成功；无法验证时说明原因和剩余风险。
- 调试外部 API、协议或 SDK 时先查官方文档、官方示例或源码，逐字段比对请求。无证据不归因；同方向失败两轮后改用参考实现、已知问题或工作版本 Diff。

## 工具、检索与汇报

- 优先使用精确检索和局部读取；文本或文件搜索首选 `rg`/`rg --files`。
- 修改文件优先使用清晰补丁，避免难审计的大段替换命令。保留用户已有改动，不覆盖无关的脏工作区内容。
- 凡声称「已搜索」「已验证」或引用官方依据，必须实际完成有效查询并核对可信来源；未找到直接证据时明确说明。
- 中间更新简短说明当前结论、下一步和阻塞；最终汇报只保留关键结果、改动路径、验证结果和必要的后续事项。

## Git 规则

- 可直接执行只读或低风险本地操作，如 `status`、`diff`、`log`、`show` 和 `branch --show-current`。
- 未经明确要求不提交 Commit。需要提交时，使用中文具体描述，前缀限 `init:`、`feat:`、`fix:`、`refactor:`、`docs:`、`chore:`，不添加 `Co-Authored-By`。
- `reset`、`checkout --`、`restore` 覆盖工作区、`clean`、Rebase、改历史、Push、Force Push、Tag、Release 和任何远端变更必须先确认。
- 不假定所有项目使用相同分支模型，优先遵循仓库现有规范。

## Agent Hub 与浏览器自动化

- Agent Hub 根目录：`{HUB}`；MCP 唯一配置源：`{HUB}/registry/mcp.manifest.json`；共享 Skills：`{HUB}/skills`。
- 修改 MCP 时先更新 Manifest，再运行 `agent-hub-sync`；不要把秘密写入 Manifest 或生成配置。广泛覆盖配置前在 `{HUB}/backups` 创建时间戳备份。
- MCP 和 Skills 清单以当前运行时及 Manifest 为准，不在本文件维护易过时的静态列表。
- 浏览器自动化默认优先使用 Agent Hub 配置的 Playwright；使用现有登录状态或执行对外操作时仍遵守授权边界。

## 文件交付

- Codex 生成的用户交付文件默认保存到当前项目路径下；如需隔离多个交付文件，可在当前项目路径下按独立任务建立子目录，不得把无关任务的文件混放。
- 如建立任务子目录，统一命名为 `YYYY-MM-DD-任务概括`，日期使用当前本地日期，任务概括应简短、可辨识，并移除路径不允许的字符。
- 同一任务产生的多个交付文件写入同一任务子目录；未建立任务子目录时，直接写入当前项目路径。
- 写入交付文件前先确保目标目录存在，最终回复优先提供当前项目路径下文件的可点击路径。
- 用户明确指定其他路径，或任务是在现有项目/仓库中修改文件时，使用用户或项目要求的位置。

## 完成前自检

- 每项改动都能追溯到用户请求，没有偷偷扩展功能或重构。
- 安全红线、隐私要求和项目规范均已遵守。
- 编码任务已验证，或已明确说明无法验证的原因及风险。
- 写作任务符合用户指定的语言、风格和格式。
- 汇报中的搜索、验证和完成状态都有证据支持。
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
  # shellcheck disable=SC1091
  source .venv/bin/activate
  uv pip install browser-use || true
  cat > "$HUB/browser-use/browser-use-task.py" <<'PY'
#!/usr/bin/env python3
"""Optional browser-use runner. Requires provider API keys configured in env."""
import asyncio, os, sys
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
