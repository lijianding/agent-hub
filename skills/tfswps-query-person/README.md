# tfswps-query-person

`tfswps-query-person` 用于查询当前日期、指定日期、本周或本月的条线负责人信息。技能优先读取金山/WPS/腾讯值班表，在共享文档缺失、不可读或负责人字段不完整时，再通过 TFS 2018 查询需求侧证据做补充。

## 使用说明

技能目录：

```bash
/Users/mac/.codex/skills/tfswps-query-person
```

常用命令：

```bash
cd /Users/mac/.codex/skills/tfswps-query-person

# 检查 TFS MCP 是否可用
python3 scripts/query_tfs.py doctor

# 检查 KDocs CLI 是否可用
python3 scripts/query_kdocs.py doctor

# 读取单个金山共享文档
python3 scripts/query_kdocs.py read-share --url "https://www.kdocs.cn/l/xxxxx"

# 批量读取值班表源
python3 scripts/query_kdocs.py read-source-set \
  --source-json references/source-documents.json \
  --output-dir /tmp/tfswps-query-person-kdocs

# 解析值班表导出结果
python3 scripts/extract_owners.py \
  --target-date 2026-05-20 \
  --input /tmp/tfswps-query-person-kdocs/门急诊现场值班表_1.json \
  --source-json references/source-documents.json

# 对某一条线执行 TFS 兜底
python3 scripts/query_tfs.py owner-fallback --line "院感" --target-date 2026-05-20
```

典型工作流：

1. 先用 `query_kdocs.py read-source-set` 批量拉取值班表。
2. 再用 `extract_owners.py` 从导出结果里抽取今天的值班人员。
3. 对没有命中或负责人字段不完整的条线，调用 `query_tfs.py owner-fallback` 做 TFS 兜底。

## 前置环境

运行环境：

- macOS
- `python3`
- `node`
- WinCode 已安装

KDocs 相关：

- 脚本优先寻找 `kdocs-cli`
- 若存在固定路径版本，会优先尝试 `/Users/mac/.local/bin/kdocs-cli`
- 若本机使用的是技能内打包安装器，则会尝试 `/Users/mac/Downloads/kdocs/scripts/setup.sh`

TFS 相关：

- 依赖 WinCode 内置 TFS MCP
- 默认读取 `/Users/mac/WinCode/.claude/settings.json`
- 默认 MCP 服务文件：
  `/Applications/WinCode.app/Contents/Resources/claude-config/mcp-plugins/tfs-mcp-builtin/mcp-server.js`

源数据文件：

- 金山/腾讯值班表列表：`references/source-documents.json`
- TFS 条线映射：`references/tfs-mapping.json`

## 配置连接 MCP `tfs2018`

本技能不单独保存 TFS 凭据，而是复用 WinCode 的 MCP 配置。

配置文件：

```bash
/Users/mac/WinCode/.claude/settings.json
```

需要存在的 MCP 配置结构示例：

```json
{
  "mcpServers": {
    "tfs2018": {
      "command": "node",
      "args": [
        "/Applications/WinCode.app/Contents/Resources/claude-config/mcp-plugins/tfs-mcp-builtin/mcp-server.js"
      ],
      "env": {
        "TFS_PAT": "your_pat_here",
        "TFS_DEFAULT_COLLECTION": "WINNING-6.0"
      }
    }
  }
}
```

校验方式：

```bash
cd /Users/mac/.codex/skills/tfswps-query-person
python3 scripts/query_tfs.py doctor
```

成功时会返回：

- `settings_path`
- `server_path`
- `tool_count`
- `tools`

同时会对 `TFS_PAT` 做掩码输出，不会明文打印。

## 问题处理

`query_tfs.py doctor` 报 MCP server not found：

- 确认 WinCode 已安装
- 确认 `/Applications/WinCode.app/Contents/Resources/claude-config/mcp-plugins/tfs-mcp-builtin/mcp-server.js` 存在
- 确认 `node` 可执行

`query_tfs.py doctor` 报未配置 `tfs2018`：

- 检查 `/Users/mac/WinCode/.claude/settings.json`
- 确认 `mcpServers.tfs2018` 存在
- 确认 `env.TFS_PAT` 与 `env.TFS_DEFAULT_COLLECTION` 已配置

`query_tfs.py owner-fallback` 能启动 MCP，但 TFS 查询失败：

- 先运行 `python3 scripts/query_tfs.py call --tool tfs_get_collections --args '{}'`
- 如果集合列表能返回，说明 MCP 可用，问题通常在具体查询参数或 TFS 端接口兼容
- 当前技能会优先走 MCP；如果 MCP 查询 WIQL 失败，需要检查 WinCode 内置 TFS MCP 实现与当前 TFS 版本的兼容性

`query_kdocs.py doctor` 报 `Missing installer` 或找不到 `kdocs-cli`：

- 说明本机没有 `kdocs-cli`，且 `/Users/mac/Downloads/kdocs/scripts/setup.sh` 也不存在
- 需要补齐 `kdocs-cli` 安装路径，或者把脚本中的路径改成当前机器上的实际位置

金山文档可以打开，但批量读取失败：

- 优先检查共享链接是否仍有效
- 确认 `references/source-documents.json` 中的 URL 仍是公开可访问地址
- 若 KDocs CLI 不可用，可考虑改为 WinCode 内置 `online-docs-reader` MCP 作为读取通道

负责人结果不完整：

- 先检查值班表是否真的写了产品/开发/测试三个角色
- 再看 `references/tfs-mapping.json` 中该条线的 `collection`、`projects`、`keywords` 是否准确
- 如条线命名发生变化，优先补充映射文件

## 目录说明

- `SKILL.md`：技能说明与工作流
- `README.md`：使用说明、环境准备、MCP 配置、故障处理
- `scripts/query_kdocs.py`：KDocs 读取桥接
- `scripts/query_tfs.py`：TFS MCP 读取桥接
- `scripts/extract_owners.py`：值班表结构解析与负责人抽取
- `references/source-documents.json`：值班表源列表
- `references/tfs-mapping.json`：条线到 TFS 集合/项目/关键词映射
