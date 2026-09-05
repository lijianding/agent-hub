#!/usr/bin/env python3
import argparse, json, os, shutil, stat, tomllib
from pathlib import Path
from typing import Any, Dict

HOME = Path.home()
HUB = Path(os.environ.get('AGENT_HUB_HOME', HOME / 'agent-hub')).expanduser()
STAMP = os.environ.get('AGENT_HUB_STAMP') or __import__('datetime').datetime.now().strftime('%Y%m%d-%H%M%S')
MANIFEST = HUB / 'registry' / 'mcp.manifest.json'
CODEX_MCP_BEGIN = '# BEGIN agent-hub managed MCP'
CODEX_MCP_END = '# END agent-hub managed MCP'
CODEX_ROOT_BEGIN = '<!-- BEGIN agent-hub external MCP root -->'
CODEX_ROOT_END = '<!-- END agent-hub external MCP root -->'
LEGACY_CODEX_MCP_NAMES = {
    'online-docs-reader',
    'wincode-filesystem',
    'wincode-mcp-6',
    'wincode-open-websearch',
    'wincode-tfs2018',
}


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


def write_text(path: Path, text: str, mode: int | None = None, backup_existing: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if backup_existing:
        backup(path)
    path.write_text(text, encoding='utf-8')
    if mode is not None:
        path.chmod(mode)
    log(f'wrote: {path}')


def write_json(path: Path, obj: Any, backup_existing: bool = True) -> None:
    write_text(
        path,
        json.dumps(obj, indent=2, ensure_ascii=False) + '\n',
        backup_existing=backup_existing,
    )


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


def codex_mcp_section_name(line: str) -> str | None:
    stripped = line.strip()
    prefix = '[mcp_servers.'
    if not stripped.startswith(prefix):
        return None
    rest = stripped[len(prefix):]
    if rest.startswith('"'):
        try:
            return json.JSONDecoder().raw_decode(rest)[0]
        except (json.JSONDecodeError, TypeError):
            return None
    return rest.split(']', 1)[0].split('.', 1)[0]


def strip_codex_mcp_sections(text: str, managed_names: set[str]) -> str:
    kept: list[str] = []
    skipping = False
    in_managed_block = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == CODEX_MCP_BEGIN:
            in_managed_block = True
            continue
        if in_managed_block:
            if stripped == CODEX_MCP_END:
                in_managed_block = False
            continue
        section_name = codex_mcp_section_name(line)
        if section_name is not None:
            skipping = section_name in managed_names
        elif stripped.startswith('['):
            skipping = False
        if not skipping:
            kept.append(line)
    while kept and not kept[-1].strip():
        kept.pop()
    return '\n'.join(kept).strip() + '\n\n' if kept else ''


def codex_preserved_env(path: Path) -> Dict[str, Dict[str, str]]:
    if not path.exists():
        return {}
    try:
        data = tomllib.loads(path.read_text(encoding='utf-8'))
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    manifest_servers = json.loads(MANIFEST.read_text(encoding='utf-8'))['mcpServers']
    result: Dict[str, Dict[str, str]] = {}
    for name, conf in manifest_servers.items():
        configured_env = data.get('mcp_servers', {}).get(name, {}).get('env', {})
        for key, template in conf.get('env', {}).items():
            if template == f'${{{key}}}' and configured_env.get(key):
                result.setdefault(name, {})[key] = str(configured_env[key])
    return result


def render_codex_server_toml(
    name: str,
    conf: Dict[str, Any],
    preserved_env: Dict[str, str] | None = None,
) -> str:
    conf = dict(conf)
    preserved_env = preserved_env or {}
    inherited_env = list(conf.get('env_vars', []))
    rendered_env = {}
    for key, value in conf.get('env', {}).items():
        match = __import__('re').fullmatch(r'\$\{([A-Z][A-Z0-9_]*)\}', str(value))
        if match and match.group(1) == key:
            if key in preserved_env:
                rendered_env[key] = preserved_env[key]
            else:
                inherited_env.append(key)
        else:
            rendered_env[key] = value
    lines = [f'[mcp_servers.{toml_str(name)}]']
    for key in ['type', 'command', 'url', 'bearer_token_env_var', 'startup_timeout_sec', 'enabled']:
        if key in conf:
            lines.append(f'{key} = {toml_value(conf[key])}')
    if 'args' in conf:
        lines.append(f'args = {toml_value(conf.get("args", []))}')
    if conf.get('headers'):
        lines.append('')
        lines.append(f'[mcp_servers.{toml_str(name)}.http_headers]')
        for k, v in conf['headers'].items():
            lines.append(f'{k} = {toml_value(v)}')
    if inherited_env:
        lines.append(f'env_vars = {toml_value(sorted(set(inherited_env)))}')
    if rendered_env:
        lines.append('')
        lines.append(f'[mcp_servers.{toml_str(name)}.env]')
        for k, v in rendered_env.items():
            lines.append(f'{k} = {toml_value(v)}')
    return '\n'.join(lines) + '\n'


def render_codex_toml(env_fallback: Path | None = None) -> str:
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    managed_names = set(manifest['mcpServers']) | LEGACY_CODEX_MCP_NAMES
    current = HOME / '.codex' / 'config.toml'
    preserved_env = codex_preserved_env(env_fallback) if env_fallback else {}
    for name, env in codex_preserved_env(current).items():
        preserved_env.setdefault(name, {}).update(env)
    if current.exists():
        base = strip_codex_mcp_sections(current.read_text(encoding='utf-8'), managed_names)
    else:
        base = ''
    root = replace_vars(manifest['external_mcp_root'], 'codex')
    lines = [
        base.rstrip(),
        CODEX_MCP_BEGIN,
        '# Managed by agent-hub; edit ~/agent-hub/registry/mcp.manifest.json then run agent-hub-sync',
        f'# Default external MCP root: {root}',
    ]
    for name, conf in servers_for('codex').items():
        lines.append(render_codex_server_toml(name, conf, preserved_env.get(name)).rstrip())
    lines.append(CODEX_MCP_END)
    return '\n\n'.join(x for x in lines if x.strip()) + '\n'


def render_codex_agents_md(text: str) -> str:
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    root = replace_vars(manifest['external_mcp_root'], 'codex')
    pattern = __import__('re').compile(
        rf'\n?{__import__("re").escape(CODEX_ROOT_BEGIN)}.*?{__import__("re").escape(CODEX_ROOT_END)}\n?',
        __import__('re').DOTALL,
    )
    base = pattern.sub('\n', text).rstrip()
    block = (
        f'{CODEX_ROOT_BEGIN}\n'
        '## Codex 外部 MCP 默认路径\n\n'
        f'- 默认从 `{root}` 查找和维护本地外部 MCP。\n'
        f'- MCP 配置唯一来源为 `{HUB}/registry/mcp.manifest.json`；不要绕过 Manifest 直接维护重复配置。\n'
        f'{CODEX_ROOT_END}'
    )
    return f'{base}\n\n{block}\n'


def write_codex_config(env_fallback: Path | None = None) -> None:
    write_text(HOME / '.codex' / 'config.toml', render_codex_toml(env_fallback), backup_existing=False)
    agents_path = HOME / '.codex' / 'AGENTS.md'
    current_agents = agents_path.read_text(encoding='utf-8') if agents_path.exists() else ''
    write_text(agents_path, render_codex_agents_md(current_agents), backup_existing=False)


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
    write_codex_config()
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

    # Antigravity CLI (agy)
    write_json(HOME / '.gemini' / 'config' / 'mcp_config.json', {
        'mcpServers': servers_for('agy')
    })

    # Project-local adapters for tools that prefer workspace config
    for project in project_dirs():
        write_json(project / '.mcp.json', {'mcpServers': servers_for(project.name)})
        write_json(project / '.continue' / 'mcpServers' / 'mcp.json', {'mcpServers': servers_for(project.name)})
        write_json(project / '.cursor' / 'mcp.json', {'mcpServers': servers_for(project.name)})
        ensure_skill_symlink(project / '.agents' / 'skills')

    write_generated_snapshots()


def write_generated_snapshots(backup_existing: bool = True) -> None:
    """Render repository-local snapshots without touching client or project configs."""
    write_json(HUB / 'generated' / 'mcp.codex.json', {'mcpServers': servers_for('codex')}, backup_existing)
    write_json(HUB / 'generated' / 'mcp.claude-desktop.json', {'mcpServers': servers_for('claude-desktop')}, backup_existing)
    write_json(HUB / 'generated' / 'mcp.cursor.json', {'mcpServers': servers_for('cursor')}, backup_existing)
    write_json(HUB / 'generated' / 'mcp.cline.json', {'mcpServers': servers_for('cline', cline_shape=True)}, backup_existing)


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
    parser = argparse.ArgumentParser(description='Render Agent Hub client configs and snapshots.')
    parser.add_argument(
        '--snapshots-only',
        action='store_true',
        help='Only update repository-local generated snapshots.',
    )
    parser.add_argument(
        '--codex-only',
        action='store_true',
        help='Update only Codex global MCP config/instructions and repository snapshots.',
    )
    parser.add_argument(
        '--codex-env-fallback',
        type=Path,
        help='One-time prior Codex config used only to preserve existing managed MCP credentials.',
    )
    args = parser.parse_args()
    if not MANIFEST.exists():
        raise SystemExit(f'missing manifest: {MANIFEST}')
    if args.snapshots_only:
        write_generated_snapshots()
        return
    if args.codex_only:
        write_codex_config(args.codex_env_fallback)
        write_generated_snapshots(backup_existing=False)
        return
    write_agent_configs()
    write_wrappers()
    log('render complete')

if __name__ == '__main__':
    main()
