# WinAi Skills 安装工具

从公司 TFS 仓库查找并安装 WinAi 技能到本地开发环境。

## 功能特性

- 🔍 **搜索技能**：按关键词搜索可用技能
- 📦 **一键安装**：安装指定技能或所有技能
- 📤 **上传技能**：上传新技能到公司仓库
- 🔄 **自动更新**：从远程仓库同步最新技能
- 🔗 **智能链接**：自动链接到 Cursor、Codex（如果存在）
- 🖥️ **跨平台**：支持 macOS、Linux、Windows

## 安装依赖

```bash
pip install pyyaml
```

## 命令参考

```bash
# 搜索技能
python3 scripts/main.py --search git

# 安装指定技能
python3 scripts/main.py git-commit

# 列出所有技能
python3 scripts/main.py --list

# 更新缓存
python3 scripts/main.py --update

# 离线模式
python3 scripts/main.py --offline --list

# 上传技能
python3 scripts/main.py --upload SKILL_NAME

# 列出可上传的技能
python3 scripts/main.py --upload-list
```

## 安装逻辑

```
TFS 仓库 → ~/.cache/WinAi-Skills/skills/ (缓存)
         → ~/.claude/skills/ (副本)
         → ~/.cursor/skills/ (链接)
         → ~/.codex/skills/ (链接)
```

## 配置

配置文件位于 `references/config.yaml`：

```yaml
repository:
  url: "http://tfs2018-web.winning.com.cn:8080/tfs/WINNING-6.0/_git/WinAi-Skills"
  branch: "master"
  cache_dir: "~/.cache/WinAi-Skills"

targets:
  claude:
    path: "~/.claude/skills/"
    mode: "copy"
  cursor:
    path: "~/.cursor/skills/"
    mode: "link"
  codex:
    path: "~/.codex/skills/"
    mode: "link"
```

## 跨平台支持

| 特性 | macOS/Linux | Windows |
|------|-------------|---------|
| 符号链接 | ✅ 原生支持 | ⚠️ 需要权限，失败则复制 |
| 路径处理 | ✅ pathlib | ✅ pathlib |
| 网络凭据 | ~/.netrc | %USERPROFILE%/_netrc |

## 目录结构

```
win-find-skills/
├── SKILL.md                      # 技能定义
├── README.md                     # 使用文档
├── scripts/
│   ├── __init__.py
│   ├── main.py                   # 命令行入口
│   ├── cache_manager.py          # 缓存管理
│   ├── search_engine.py          # 搜索引擎
│   ├── installer.py              # 安装器
│   ├── skill_parser.py           # SKILL.md 解析
│   └── ui.py                     # 交互界面
├── references/
│   └── config.yaml               # 配置文件
└── tests/
    └── test_installer.py
```

## 测试

```bash
cd .claude/skills/win-find-skills
python -m pytest tests/ -v
```
