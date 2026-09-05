# Agent Hub MCP 配置

> 本文件由 `scripts/build-agent-index.py` 根据 `registry/mcp.manifest.json` 自动生成，请勿手工维护服务清单。

- MCP count: `10`
- Source of truth: `registry/mcp.manifest.json`

## MCP 服务器

| 名称 | 传输方式 | 命令或 URL | 凭据来源 |
| --- | --- | --- | --- |
| `5xChat2SQL` | `stdio` | `python3 ${AGENT_HUB_HOME}/mcp/5xChat2SQL/mcp-wrapper/mcp_server.py` | `-` |
| `context7` | `stdio` | `npx -y @upstash/context7-mcp@4.0.1` | `-` |
| `filesystem` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/packages/server-filesystem/node_modules/@modelcontextprotocol/server-f...` | `-` |
| `open-websearch` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/open-websearch/node_modules/open-websearch/build/index.js` | `-` |
| `playwright` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/packages/playwright-mcp/node_modules/@playwright/mcp/cli.js --headless` | `-` |
| `PMIS-MCP` | `stdio` | `python3 ${AGENT_HUB_HOME}/mcp/pmis/pmis_mcp_remote.py` | `disabled` |
| `tfs2018` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/tfs2018/dist/index.js` | `TFS_PAT` |
| `wiki-mcp` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/wiki-mcp/dist/index.js` | `CONFLUENCE_TOKEN` |
| `wincode-api` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/wincode-api/mcp-server.js` | `WINCODE_API_KEY` |
| `winmatrix` | `streamable-http` | `https://winmatrix.winning.com.cn/winmatrix/mcp` | `-` |

## 维护流程

```bash
python3 scripts/validate-agent-hub.py
python3 scripts/build-agent-index.py
agent-hub-sync
```

Manifest 中只允许引用环境变量保存凭据；filesystem 根目录、命令路径、重复服务和版本固定规则由验证脚本检查。
