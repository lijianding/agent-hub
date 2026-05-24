---
name: git-clone
description: Git 仓库克隆与管理工具 - 支持 TFS 服务器的仓库拉取、更新、列表和清理操作
tags: [git, repository, tfs]
allowed-tools: Bash, Read, AskUserQuestion
output_format: plain_text
---

# Git 仓库管理工具

管理 TFS Git 仓库的克隆、更新、列表和清理操作。

## 使用时机

用户需要：
- 拉取 TFS 仓库到本地
- 更新已有仓库到最新代码
- 查看已克隆的仓库列表
- 清理不再需要的仓库
- 配置 TFS Git 认证凭据

## 配置

### 配置优先级（从高到低）

1. **环境变量** (推荐用于 CI/CD)
2. **全局配置文件** (`~/.cache/skills/git-clone/config.yaml`)
3. **项目配置文件** (`./config.yaml` 的 `storage.git` 节点)
4. **默认值** (`storage/repos`)

### 环境变量（推荐）

```bash
# 设置 TFS 认证凭据（推荐用于 CI/CD 环境）
export GIT_CLONE_USERNAME="your-username"
export GIT_CLONE_PASSWORD="your-password"

# 可选：自定义仓库存储目录
export GIT_CLONE_REPOS_DIR="custom/repos/path"
```

**环境变量优势**：
- 密码不落盘，更安全
- CI/CD 环境友好
- 临时覆盖配置文件

### 全局配置文件（推荐）

**位置**: `~/.cache/skills/git-clone/config.yaml`

```yaml
# Git 凭据配置
git:
  # TFS 用户名（邮箱前缀）
  username: "your-username"

  # 密码配置（二选一）
  # 方式1: 明文密码（直接配置，方便使用）
  password: "your-password"

  # 方式2: 加密密码（更安全，使用 base64 编码）
  # password_encrypted: "Z0FB..."

# 存储配置
storage:
  # 仓库存储目录 - 所有克隆的仓库统一存放在此目录
  # 避免代码分散在各处，便于管理和清理
  repos_dir: "/winning/winex-repo/storage/repos"
```

**配置说明**：
- `storage.repos_dir`: 指定所有仓库的存储位置
  - 支持相对路径（相对于当前工作目录）
  - 支持绝对路径（推荐使用绝对路径）
  - 示例：
    - `"/winning/winex-repo/storage/repos"` - 绝对路径（推荐）
    - `"storage/repos"` - 相对路径（默认值）
    - `"~/repos"` - 用户目录

**首次使用配置**：
```bash
# 1. 创建配置目录
mkdir -p ~/.cache/skills/git-clone

# 2. 创建或编辑配置文件
cat > ~/.cache/skills/git-clone/config.yaml << 'EOF'
git:
  username: "your-username"
  password: "your-password"
storage:
  repos_dir: "/winning/winex-repo/storage/repos"
EOF

# 3. 或使用命令行配置（会交互式提示输入用户名密码）
python3 ~/.claude/skills/git-clone/scripts/main.py config
```

### 配置文件管理

**查看当前配置**：
```bash
# 查看配置文件内容
cat ~/.cache/skills/git-clone/config.yaml

# 通过命令查看（会显示用户名和配置文件路径）
python3 ~/.claude/skills/git-clone/scripts/main.py config
```

**修改配置**：
```bash
# 方式1: 直接编辑配置文件
vim ~/.cache/skills/git-clone/config.yaml

# 方式2: 重新配置凭据（会提示输入用户名和密码）
python3 ~/.claude/skills/git-clone/scripts/main.py config
```

**修改存储目录**：
```bash
# 编辑配置文件中的 storage.repos_dir 字段
vim ~/.cache/skills/git-clone/config.yaml

# 修改后，新克隆的仓库会存储到新目录
# 已有的仓库仍然在旧目录，需要手动迁移或重新克隆
```

## 仓库存储结构

所有仓库采用**按分支存储**的方式，统一存储在配置的 `repos_dir` 目录下（默认: `/winning/winex-repo/storage/repos`）。

**存储结构**：
```
/winning/winex-repo/storage/repos/
└── <仓库名>/
    └── <分支名>/
        └── [源代码文件]
```

**实际示例**：
```
/winning/winex-repo/storage/repos/
├── winning-web-carnation/
│   └── sr-next/                    # sr-next 分支的完整源码
│       ├── src/
│       ├── package.json
│       ├── .git/
│       └── ...
├── winning-web-portal/
│   └── RC_250815/                  # RC_250815 分支的完整源码
│       ├── src/
│       ├── package.json
│       ├── .git/
│       └── ...
└── winning-mis-web/
    └── master/                     # master 分支的完整源码
        ├── src/
        ├── package.json
        ├── .git/
        └── ...
```

**克隆多个分支**：
```bash
# 克隆同一个仓库的不同分支，会分别存储
python3 ~/.claude/skills/git-clone/scripts/main.py clone <URL> --branch sr-next
python3 ~/.claude/skills/git-clone/scripts/main.py clone <URL> --branch master

# 结果：
# repos/winning-web-carnation/sr-next/   (sr-next 分支)
# repos/winning-web-carnation/master/    (master 分支)
```

**优势**：
- ✅ 所有代码集中管理，不会散落在各个目录
- ✅ 便于清理和备份
- ✅ 支持同一仓库的多个分支独立存储
- ✅ 不同分支的修改互不干扰
- ✅ 方便对比不同分支的代码

## 执行流程

### 首次使用

1. 检测全局配置文件中的 git 凭据
2. 如果不存在，交互式收集用户名和密码：
   - 使用 `AskUserQuestion` 收集用户名
   - 使用 `AskUserQuestion` 收集密码（或通过 Bash read -s）
3. 根据需要选择加密或明文保存
4. 更新全局配置文件，写入 `git.username` 和 `git.password`/`git.password_encrypted`
5. 提示配置已保存

### 无参数调用

使用 `AskUserQuestion` 显示操作选项：
- 拉取仓库
- 更新仓库
- 列表仓库
- 清理仓库
- 重新配置凭据

根据用户选择执行相应操作。

### 拉取仓库

1. 询问仓库 URL
2. 询问分支名称（默认 main）
3. 调用脚本执行克隆
4. 显示结果

### 更新仓库

1. 扫描已有仓库
2. 让用户选择要更新的仓库（或全部更新）
3. 调用脚本执行更新
4. 显示更新前后 commit 对比

### 列表仓库

1. 调用脚本扫描 storage/repos
2. 格式化显示表格

### 清理仓库

1. 列出可清理的仓库
2. 使用 `AskUserQuestion` 让用户选择
3. 确认后执行清理
4. 显示释放空间

## 命令参考

```bash
# 脚本路径（全局安装）
SCRIPT="$HOME/.claude/skills/git-clone/scripts/main.py"

# 配置凭据
python3 $SCRIPT config

# 拉取仓库（使用命令行参数）
python3 $SCRIPT clone <url> [--branch <branch>] [--username <user>] [--password <pass>]

# 拉取仓库（使用环境变量）
export GIT_CLONE_USERNAME="your-username"
export GIT_CLONE_PASSWORD="your-password"
python3 $SCRIPT clone <url> [--branch <branch>]

# 更新仓库
python3 $SCRIPT update [<repo-name>] [-b <branch>]
python3 $SCRIPT update --all

# 列表仓库
python3 $SCRIPT list

# 清理仓库
python3 $SCRIPT clean [<repo-name>] [-b <branch>]
```

## 示例

```bash
# 方法1: 使用命令行参数（推荐用于 Claude Code）
python3 ~/.claude/skills/git-clone/scripts/main.py clone \
  "http://tfs2018-web.winning.com.cn/tfs/DefaultCollection/Project/_git/repo-name" \
  --branch sr-next \
  --username "公司邮箱前缀" \
  --password "公司邮箱密码"

# 方法2: 使用环境变量
export GIT_CLONE_USERNAME="公司邮箱前缀"
export GIT_CLONE_PASSWORD="your-password"
python3 ~/.claude/skills/git-clone/scripts/main.py clone \
  "http://tfs2018-web.winning.com.cn/tfs/DefaultCollection/Project/_git/repo-name" \
  --branch sr-next

# 方法3: 使用配置文件
python3 ~/.claude/skills/git-clone/scripts/main.py config
# 按提示输入用户名密码后，即可直接克隆
python3 ~/.claude/skills/git-clone/scripts/main.py clone \
  "http://tfs2018-web.winning.com.cn/tfs/DefaultCollection/Project/_git/repo-name" \
  --branch sr-next

# 更新所有仓库
python3 ~/.claude/skills/git-clone/scripts/main.py update --all

# 查看仓库列表
python3 ~/.claude/skills/git-clone/scripts/main.py list

# 清理指定仓库
python3 ~/.claude/skills/git-clone/scripts/main.py clean repo-name sr-next
```

## 凭据配置优先级

1. **命令行参数** `--username` / `--password` (最高，适合 Claude Code)
2. **环境变量** `GIT_CLONE_USERNAME` / `GIT_CLONE_PASSWORD`
3. **全局配置文件** `~/.cache/skills/git-clone/config.yaml`

## 错误处理

- **认证失败**: 提示检查用户名密码，提供重新配置选项
- **仓库已存在**: 自动执行更新操作
- **网络问题**: 提示重试
- **磁盘空间不足**: 提前检查并提示
