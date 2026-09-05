# Agent Hub

Agent Hub 是本机多个 AI 客户端共享 MCP、Skills 和运行规范的控制仓库。MCP 的唯一配置源是 `registry/mcp.manifest.json`，本地外部 MCP 默认根目录是 `/Users/mac/agent-hub/mcp`，生成配置不得手工维护。

## 仓库边界

核心维护范围：

- `registry/`：MCP 和外部组件清单。
- `scripts/`：配置生成、同步与验证工具。
- `skills/`：共享 Skills。
- `docs/`：自动生成的 Agent/MCP 索引。
- `generated/`：由 Manifest 渲染的客户端配置快照。
- `tests/`：Agent Hub 自身的回归测试。

浏览器 profile、输出、日志、备份、依赖目录和虚拟环境属于本地运行状态，不进入 Git。大型上游项目按 `registry/components.json` 记录来源和版本，避免与控制面配置混合维护。

## MCP 变更流程

1. 编辑 `registry/mcp.manifest.json`。
2. 运行 `python3 scripts/validate-agent-hub.py`。
3. 运行 `python3 scripts/build-agent-index.py` 更新文档索引。
4. 检查差异和备份范围后运行 `agent-hub-sync` 应用到各客户端。
5. 再次运行验证脚本，确认生成配置与 Manifest 一致。

只同步 Codex 时运行 `python3 scripts/render-agent-configs.py --codex-only`；该模式保留 Codex 中非 Agent Hub 管理的 MCP。

## 安全规则

- Manifest 只引用环境变量，不保存 Token、PAT、密码或密钥。
- filesystem MCP 仅授权明确列出的目录，不授权整个 Home。
- npm MCP 包固定版本，升级时先核对官方发布信息并运行验证。
- 改写 Git 历史、清理运行数据或覆盖全局客户端配置前必须确认并保留可恢复备份。

## 常用命令

```bash
python3 scripts/validate-agent-hub.py
python3 -m unittest discover -s tests -v
python3 scripts/build-agent-index.py
```

详细 MCP 清单见 `mcp/README.md`，完整 Agent 索引见 `docs/agent-hub-index.md`。
