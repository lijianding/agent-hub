#!/usr/bin/env python3
"""
WorkBuddy → Agent-hub 双向同步脚本

同步方向：
  - Skills:  ~/.workbuddy/skills/ → /Users/mac/agent-hub/skills/
  - MCP:     ~/.workbuddy/mcp.json → /Users/mac/agent-hub/mcp/mcp-config.json
"""
import json
import os
import shutil
import sys
from pathlib import Path
from datetime import datetime

WB_SKILLS = Path.home() / ".workbuddy" / "skills"
AH_SKILLS = Path("/Users/mac/agent-hub/skills")
WB_MCP = Path.home() / ".workbuddy" / "mcp.json"
AH_MCP = Path("/Users/mac/agent-hub/mcp/mcp-config.json")

log_lines = []

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    log_lines.append(line)
    print(line)

def sync_skills():
    """将 WB 中新增的非软链接 skill 复制到 agent-hub"""
    if not WB_SKILLS.exists():
        log("⚠️  WB skills 目录不存在，跳过")
        return 0

    copied = 0
    for item in WB_SKILLS.iterdir():
        if not item.is_dir():
            continue
        # 跳过软链接（已经是 agent-hub 的内容）
        if item.is_symlink():
            continue

        target = AH_SKILLS / item.name
        if target.exists():
            continue  # 已存在，跳过

        try:
            shutil.copytree(item, target)
            log(f"  ✅ skills: {item.name}")
            copied += 1
        except Exception as e:
            log(f"  ❌ skills: {item.name} - {e}")

    log(f"Skills 同步完成，新增 {copied} 个")
    return copied


def sync_mcp():
    """将 WB 的 MCP servers 合并到 agent-hub 配置中"""
    if not WB_MCP.exists():
        log("⚠️  WB mcp.json 不存在，跳过")
        return 0

    with open(WB_MCP, "r") as f:
        wb_config = json.load(f)

    with open(AH_MCP, "r") as f:
        ah_config = json.load(f)

    wb_servers = wb_config.get("mcpServers", {})
    ah_servers = ah_config.get("mcpServers", {})

    # 找出 WB 中有而 agent-hub 中没有的 server
    new_servers = {k: v for k, v in wb_servers.items() if k not in ah_servers}
    # 找出两边都有但值不同的 server
    changed_servers = {k: v for k, v in wb_servers.items() if k in ah_servers and v != ah_servers[k]}

    if not new_servers and not changed_servers:
        log("MCP 配置无变化，跳过")
        return 0

    # 合并
    ah_config["mcpServers"].update(new_servers)
    ah_config["mcpServers"].update(changed_servers)

    with open(AH_MCP, "w") as f:
        json.dump(ah_config, f, ensure_ascii=False, indent=2)

    for k in new_servers:
        log(f"  ➕ MCP: {k}")
    for k in changed_servers:
        log(f"  🔄 MCP: {k}")
    log(f"MCP 同步完成，新增 {len(new_servers)}，更新 {len(changed_servers)}")
    return len(new_servers) + len(changed_servers)


def main():
    log("=== WorkBuddy → Agent-hub 同步开始 ===")
    s = sync_skills()
    m = sync_mcp()
    log(f"=== 同步结束 (skills:{s}, mcp:{m}) ===")

    # 写日志到 agent-hub
    log_path = Path("/Users/mac/agent-hub/logs")
    log_path.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    with open(log_path / f"sync_{today}.log", "a") as f:
        f.write("\n".join(log_lines) + "\n")

    return 0 if (s >= 0 and m >= 0) else 1


if __name__ == "__main__":
    sys.exit(main())
