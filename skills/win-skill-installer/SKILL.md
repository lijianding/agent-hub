---
name: win-skill-installer
description: |
  从公司 TFS 仓库搜索并安装 WinAi 技能和 MCP 服务器。

  触发场景：用户说"安装技能"、"搜索技能"、"更新技能"、"下载技能"、
  "有什么技能"、"查看可用技能"、"安装MCP"、"搜索MCP"、"卸载MCP"等。

  核心功能：
  1. 技能 - 搜索、安装（符号链接）
  2. MCP - 搜索、安装（自动配置)、卸载
tags: [skills, installer, tfs, mcp]
allowed-tools: Bash, AskUserQuestion
---

# WinAi Skill & MCP Installer

精简的技能和 MCP 管理工具。

## 工作原理

### 技能
```
TFS 仓库 ──git clone──→ ~/.cache/WinAi-Skills/skills/ (缓存)
                                          │
                                          │ 符号链接
                                          ↓
                                    ~/.claude/skills/ (全局目录)
```

### MCP
```
TFS 仓库 ──git clone──→ ~/.cache/WinAi-Skills/mcp/ (缓存)
                                          │
                                          │ npm install + build (直接在缓存目录)
                                          ↓
                                    更新 mcpServers 配置 (指向缓存路径)
                                          ↓
                                    ~/.claude.json (Claude 配置)
```

## 使用时机

用户需要：
- 搜索/浏览可用技能
- 安装技能到本地
- 更新技能到最新版本
- 搜索/浏览可用 MCP
- 安装 MCP 到本地（自动配置)
- 卸载已安装的 MCP

## 执行流程

### 通用步骤（必须执行）

**每次被触发时，必须先更新本地缓存，再进行查找操作：**

```bash
python ~/.claude/skills/win-skill-installer/scripts/main.py --update
```

> `--update` 会自动检测已安装的 MCP 并重新编译（`npm install` + `npm run build`），无需手动操作。

### 技能操作

1. 搜索技能 → 搜索命令
2. 使用 `AskUserQuestion` 确认安装
3. 执行安装命令

### MCP 操作

1. 搜索/列出 MCP
2. 使用 `AskUserQuestion` 确认安装
3. 执行安装命令（自动更新 ~/.claude.json）

### tfs-mcp 特殊安装流程

**当安装 tfs-mcp 时，需要执行以下步骤：**

1. **安装依赖** - 在缓存目录 `~/.cache/WinAi-Skills/mcp/tfs-mcp` 执行 `npm install`
2. **编译** - 执行 `npm run build`
3. **获取令牌** - 使用 `AskUserQuestion` 询问用户的 TFS 个人访问令牌 (PAT)
4. **确认集合** - 询问默认集合，默认值为 `WINNING-6.0`，用户可自行输入其他集合
5. **更新配置** - 将以下配置写入 `~/.claude.json` 的 `mcpServers` 中：

```json
"mcpServers": {
  "tfs-mcp": {
    "command": "node",
    "args": ["<真实路径>/.cache/WinAi-Skills/mcp/tfs-mcp/dist/index.js"],
    "env": {
      "TFS_URL": "http://tfs2018-web.winning.com.cn:8080/tfs",
      "TFS_PAT": "<用户提供的令牌>",
      "TFS_COLLECTION": "<用户确认的集合>"
    }
  }
}
```

**注意事项：**
- `args` 中的路径需要展开 `~` 为真实路径（如 `C:/Users/用户名/`）
- Windows 路径使用正斜杠 `/` 或双反斜杠 `\\`
- 令牌和集合名称来自用户输入
- **不再复制文件**，直接使用缓存目录，节省空间和安装时间

### wiki-mcp 特殊安装流程

**当安装 wiki-mcp 时，需要执行以下步骤：**

1. **安装依赖** - 在缓存目录 `~/.cache/WinAi-Skills/mcp/wiki-mcp` 执行 `npm install`
2. **编译** - 执行 `npm run build`
3. **获取令牌** - 使用 `AskUserQuestion` 询问用户的 Confluence 个人访问令牌 (Token)
4. **确认 URL** - 询问 Confluence 地址，默认值为 `https://winwiki.winning.com.cn`，用户可自行输入其他地址
5. **更新配置** - 将以下配置写入 `~/.claude.json` 的 `mcpServers` 中：

```json
"mcpServers": {
  "wiki-mcp": {
    "command": "node",
    "args": ["<真实路径>/.cache/WinAi-Skills/mcp/wiki-mcp/dist/index.js"],
    "env": {
      "CONFLUENCE_URL": "<用户确认的地址>",
      "CONFLUENCE_TOKEN": "<用户提供的令牌>"
    }
  }
}
```

**注意事项：**
- `args` 中的路径需要展开 `~` 为真实路径（如 `C:/Users/用户名/`）
- Windows 路径使用正斜杠 `/` 或双反斜杠 `\\`
- 令牌来自用户输入，URL 使用默认值即可
- **不再复制文件**，直接使用缓存目录，节省空间和安装时间

## 命令参考

### 技能操作
```bash
# 列出所有技能
python ~/.claude/skills/win-skill-installer/scripts/main.py --list

# 搜索技能
python ~/.claude/skills/win-skill-installer/scripts/main.py --search KEYWORD

# 安装技能
python ~/.claude/skills/win-skill-installer/scripts/main.py SKILL_NAME

# 更新缓存
python ~/.claude/skills/win-skill-installer/scripts/main.py --update
```

### MCP 操作
```bash
# 列出可用 MCP
python ~/.claude/skills/win-skill-installer/scripts/main.py --mcp-list

# 搜索 MCP
python ~/.claude/skills/win-skill-installer/scripts/main.py --mcp-search KEYWORD

# 安装 MCP
python ~/.claude/skills/win-skill-installer/scripts/main.py --mcp MCP_NAME

# 列出已安装的 MCP
python ~/.claude/skills/win-skill-installer/scripts/main.py --mcp-installed

# 卸载 MCP
python ~/.claude/skills/win-skill-installer/scripts/main.py --mcp-uninstall MCP_NAME
```

## 交互示例

**安装 MCP：**
```
用户: 安装 tfs-mcp

AI 执行:
$ cd ~/.cache/WinAi-Skills/mcp/tfs-mcp && npm install && npm run build
$ # 更新 ~/.claude.json，路径指向缓存目录

安装 MCP: tfs-mcp
  目录: ~/.cache/WinAi-Skills/mcp/tfs-mcp
  正在安装依赖...
  [OK] 依赖安装完成
  正在编译...
  [OK] 编译完成
  正在更新配置...
[OK] 已安装 tfs-mcp (使用缓存目录)
```
