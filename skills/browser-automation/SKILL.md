---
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
