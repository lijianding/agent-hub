#!/usr/bin/env python3
import json
import os
import re
from pathlib import Path

HOME = Path.home()
HUB = Path(os.environ.get("AGENT_HUB_HOME", HOME / "agent-hub")).expanduser()
SKILLS_DIR = HUB / "skills"
MANIFEST_PATH = HUB / "registry" / "mcp.manifest.json"
MD_OUT = HUB / "docs" / "agent-hub-index.md"
JSON_OUT = HUB / "generated" / "agent-index.json"
MCP_README_OUT = HUB / "mcp" / "README.md"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return {}
    block = parts[1]
    data = {}
    for raw_line in block.splitlines():
        line = raw_line.strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        cleaned = value.strip().strip('"').strip("'")
        if cleaned in {"|", ">", ">-", "|-"}:
            cleaned = ""
        data[key.strip()] = cleaned
    return data


def compact_text(text: str, limit: int = 220) -> str:
    collapsed = re.sub(r"\s+", " ", text).strip()
    if len(collapsed) <= limit:
        return collapsed
    return collapsed[: limit - 3].rstrip() + "..."


def parse_skill(skill_md: Path) -> dict:
    text = read_text(skill_md)
    frontmatter = parse_frontmatter(text)
    lines = text.splitlines()

    title = ""
    summary = ""
    trigger = ""
    sections = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#"):
            sections.append(stripped.lstrip("#").strip())
        if not title and stripped.startswith("# "):
            title = stripped[2:].strip()

    body_lines = []
    in_frontmatter = text.startswith("---\n")
    frontmatter_seen = 0
    for line in lines:
        if in_frontmatter and line.strip() == "---":
            frontmatter_seen += 1
            if frontmatter_seen < 2:
                continue
            if frontmatter_seen == 2:
                in_frontmatter = False
                continue
        if in_frontmatter:
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        body_lines.append(stripped)

    if body_lines:
        summary = compact_text(body_lines[0])
    if len(body_lines) > 1:
        joined = " ".join(body_lines[:6])
        m = re.search(r"(Use when .*?\.|适用于.*?[。.]|触发场景.*?[。.])", joined, re.IGNORECASE)
        if m:
            trigger = compact_text(m.group(1))

    raw_name = frontmatter.get("name") or skill_md.parent.name
    if raw_name in {"|", ">", ">-", "|-", "-"}:
        raw_name = skill_md.parent.name

    return {
        "id": skill_md.parent.name,
        "name": raw_name,
        "title": title or skill_md.parent.name,
        "description": frontmatter.get("description") or summary,
        "trigger": trigger,
        "path": str(skill_md.parent),
        "file": str(skill_md),
        "sections": sections[:12],
    }


def classify_skill(skill: dict) -> str:
    blob = " ".join(
        [
            skill.get("id", ""),
            skill.get("name", ""),
            skill.get("title", ""),
            skill.get("description", ""),
            skill.get("trigger", ""),
        ]
    ).lower()
    categories = [
        ("browser-web", ["browser", "web", "playwright", "chrome", "docs", "kdocs", "feishu"]),
        ("coding-dev", ["code", "debug", "frontend", "backend", "git", "review", "dev"]),
        ("data-analysis", ["sql", "report", "analysis", "audit", "research", "postgres"]),
        ("automation-ops", ["automation", "workflow", "monitor", "cron", "tmux", "1password"]),
        ("content-writing", ["writer", "copy", "seo", "blog", "content", "report"]),
        ("business-domain", ["his", "tfs", "medical", "winning", "workpaper", "pmis"]),
    ]
    for category, keywords in categories:
        if any(keyword in blob for keyword in keywords):
            return category
    return "general"


def parse_mcp() -> list[dict]:
    manifest = json.loads(read_text(MANIFEST_PATH))
    records = []
    for name, conf in manifest["mcpServers"].items():
        records.append(
            {
                "name": name,
                "transport": conf.get("type", "stdio" if "command" in conf else "http"),
                "command": conf.get("command", ""),
                "args": conf.get("args", []),
                "url": conf.get("url", ""),
                "enabled": conf.get("enabled", True),
                "env": conf.get("env", {}),
                "bearer_token_env_var": conf.get("bearer_token_env_var", ""),
            }
        )
    return sorted(records, key=lambda item: item["name"].lower())


def render_markdown(skills: list[dict], mcp_servers: list[dict]) -> str:
    lines = [
        "# Agent Hub Index",
        "",
        f"- Agent Hub root: `{HUB}`",
        f"- Skills count: `{len(skills)}`",
        f"- MCP count: `{len(mcp_servers)}`",
        "- This file is generated for other agents to browse, search, and select the right skill or MCP quickly.",
        "",
        "## MCP Servers",
        "",
        "| Name | Transport | Command / URL | Notes |",
        "| --- | --- | --- | --- |",
    ]
    for mcp in mcp_servers:
        target = mcp["url"] or (mcp["command"] + (" " + " ".join(mcp["args"][:2]) if mcp["args"] else ""))
        notes = []
        if mcp["env"]:
            notes.append(f"env:{','.join(sorted(mcp['env'].keys()))}")
        if mcp["bearer_token_env_var"]:
            notes.append(f"token:{mcp['bearer_token_env_var']}")
        if not mcp["enabled"]:
            notes.append("disabled")
        lines.append(
            f"| `{mcp['name']}` | `{mcp['transport']}` | `{compact_text(target, 90)}` | `{'; '.join(notes) or 'default'}` |"
        )

    lines.extend(["", "## Skills", ""])
    for skill in skills:
        lines.append(f"### {skill['name']}")
        lines.append("")
        lines.append(f"- Category: `{skill['category']}`")
        lines.append(f"- Path: `{skill['path']}`")
        if skill["description"]:
            lines.append(f"- Description: {skill['description']}")
        if skill["trigger"]:
            lines.append(f"- Trigger: {skill['trigger']}")
        if skill["sections"]:
            lines.append(f"- Sections: {', '.join(skill['sections'][:8])}")
        lines.append("")

    lines.extend(
        [
            "## Query Guide",
            "",
            "- To find a skill by topic, search this file by domain keywords such as `tfs`, `feishu`, `browser`, `sql`, `medical`, `seo`, `git`.",
            "- To find a callable MCP, check the `MCP Servers` table first and prefer manifest-backed entries over ad hoc local scripts.",
            "- When both a skill and MCP fit a task, use the skill for workflow guidance and the MCP for execution.",
            "",
        ]
    )
    return "\n".join(lines).rstrip()


def render_mcp_readme(mcp_servers: list[dict]) -> str:
    lines = [
        "# Agent Hub MCP 配置",
        "",
        "> 本文件由 `scripts/build-agent-index.py` 根据 `registry/mcp.manifest.json` 自动生成，请勿手工维护服务清单。",
        "",
        f"- MCP count: `{len(mcp_servers)}`",
        "- Source of truth: `registry/mcp.manifest.json`",
        "",
        "## MCP 服务器",
        "",
        "| 名称 | 传输方式 | 命令或 URL | 凭据来源 |",
        "| --- | --- | --- | --- |",
    ]
    for mcp in mcp_servers:
        target = mcp["url"] or (mcp["command"] + (" " + " ".join(mcp["args"][:2]) if mcp["args"] else ""))
        credentials = []
        if mcp["bearer_token_env_var"]:
            credentials.append(mcp["bearer_token_env_var"])
        credentials.extend(sorted(key for key in mcp["env"] if re.search(r"TOKEN|PAT|KEY|PASSWORD|SECRET", key)))
        if not mcp["enabled"]:
            credentials.append("disabled")
        lines.append(
            f"| `{mcp['name']}` | `{mcp['transport']}` | `{compact_text(target, 100)}` | `{', '.join(credentials) or '-'}` |"
        )

    lines.extend(
        [
            "",
            "## 维护流程",
            "",
            "```bash",
            "python3 scripts/validate-agent-hub.py",
            "python3 scripts/build-agent-index.py",
            "agent-hub-sync",
            "```",
            "",
            "Manifest 中只允许引用环境变量保存凭据；filesystem 根目录、命令路径、重复服务和版本固定规则由验证脚本检查。",
            "",
        ]
    )
    return "\n".join(lines).rstrip()


def main() -> None:
    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    skills = [parse_skill(path) for path in skill_files]
    for skill in skills:
        skill["category"] = classify_skill(skill)
    skills.sort(key=lambda item: (item["category"], item["name"].lower()))

    mcp_servers = parse_mcp()
    payload = {
        "agent_hub_root": str(HUB),
        "skills_count": len(skills),
        "mcp_count": len(mcp_servers),
        "skills": skills,
        "mcp_servers": mcp_servers,
    }

    MD_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    MCP_README_OUT.parent.mkdir(parents=True, exist_ok=True)
    MD_OUT.write_text(render_markdown(skills, mcp_servers) + "\n", encoding="utf-8")
    JSON_OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    MCP_README_OUT.write_text(render_mcp_readme(mcp_servers) + "\n", encoding="utf-8")
    print(MD_OUT)
    print(JSON_OUT)
    print(MCP_README_OUT)


if __name__ == "__main__":
    main()
