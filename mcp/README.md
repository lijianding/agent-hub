# Agent Hub MCP 配置

本目录包含 WinCode 程序的 MCP 服务器配置和技能管理。

## 目录结构

```
/Users/mac/agent-hub/mcp/
├── mcp-config.json          # MCP 服务器总配置
├── wincode/                 # WinCode 内置 MCP 服务
│   └── online-docs-reader/  # 在线文档读取服务
├── gstack-main/             # GStack MCP 服务
├── superpowers-main/        # Superpowers MCP 服务
└── WeFlow-main/             # WeFlow MCP 服务
```

## MCP 服务器列表

| 名称 | 类型 | 描述 | 路径 |
|------|------|------|------|
| filesystem | stdio | 文件系统访问 | npx @modelcontextprotocol/server-filesystem |
| open-websearch | stdio | 网络搜索 | WinCode 内置插件 |
| tfs2018 | stdio | TFS 工作项集成 | WinCode 内置插件 |
| chrome-devtools | stdio | Chrome DevTools | WinCode 内置插件 |
| fetch | stdio | HTTP 请求 | npx @modelcontextprotocol/server-fetch |
| online-docs-reader | stdio | 在线文档读取 | agent-hub/mcp/wincode |
| 事件单明细查询 | http | 远程 MCP | https://weberp.winning.com.cn |
| 查询工作底稿信息 | http | 远程 MCP | https://weberp.winning.com.cn |

## 技能配置

默认技能路径: `/Users/mac/agent-hub/skills`

可用技能数量: 90+ 个

## 使用方式

### 1. 直接引用配置

在项目 `.claude/settings.json` 中引用此配置:

```json
{
  "mcpServers": {
    "online-docs-reader": {
      "command": "node",
      "args": ["/Users/mac/agent-hub/mcp/wincode/online-docs-reader/mcp-server.js"]
    }
  }
}
```

### 2. 环境变量配置

需要配置以下环境变量:

- `TFS_PAT`: TFS 个人访问令牌
- `MCP_HTTP_TOKEN`: HTTP MCP 认证令牌 (JWT)

### 3. 技能加载

技能通过符号链接加载到项目:

```bash
ln -sf /Users/mac/agent-hub/skills/<skill-name> /path/to/project/.claude/skills/<skill-name>
```

## 更新日期

2026-05-24