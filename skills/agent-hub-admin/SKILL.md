---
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
