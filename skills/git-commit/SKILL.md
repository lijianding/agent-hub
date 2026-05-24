---
name: git-commit
description: 智能生成 Git 提交信息 - 分析变更内容并生成符合 Conventional Commits 规范的提交信息
tags: [git, workflow, devops]
allowed-tools: Bash(git:*), Read
output_format: plain_text
---

# Git Commit Skill

## 功能描述

智能分析代码变更并生成符合规范的 Git 提交信息。

**重要限制**：必须提供 TFS 工作项号（格式 `#12345`），否则无法提交。

---

## ⚠️ 执行流程（必读）

**核心原则**：
1. 尽量减少 AskUserQuestion 调用次数，一次询问完成多个选择
2. 在关键节点提供"返回上一步"选项，提升用户体验

**流程图：**

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Git Commit Skill 流程                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ① 解析命令参数 → ② 获取变更文件 → ③ 显示文件列表                     │
│  (检查工作项号#)                                                     │
│                            ↓                                         │
│                    ④ 选择处理方式 ◄──┐                               │
│                   [可返回至此步骤]     │                               │
│                   /      |      \     │                               │
│                  /       |       \    │                               │
│        ┌────────┐   ┌────┴────┐   ┌──▼────────┐                      │
│   ⑤a  │查看部分│   │查看全部 │   │直接提交   │                        │
│   ↓    │  diff  │   │  diff   │   │          │                        │
│  [可返回]  └───┬───┘   └────┬───┘   └────┬─────┘                     │
│   │          │            │            │                            │
│   │   ⑤b 选择文件    ⑤b 显示所有     ⑥ 生成提交信息                   │
│   │      ↓            diff         (使用工作项号#)                     │
│   │   ⑤b 显示 diff ──────→────────→ ⑦ 最终确认 ◄───┐                │
│   │        ↓                        [可修改/返回]   │                │
│   │        └──────────────────────────────→───────┘                │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

**完整执行流程：**

1. **解析命令参数**
   - 检查第一个参数是否以 `#` 开头（如 `#12345`）
   - **验证工作项号**：如果没有提供工作项号，立即返回错误
     ```
     ❌ 错误：必须提供 TFS 工作项号
     正确格式：/commit #12345

     如不需要关联工作项，请联系管理员调整配置。
     ```
   - 如果提供了工作项号，提取它；其余参数按 type/scope/subject 解析

2. **获取变更文件列表**
   - 执行 `git status --porcelain` 获取变更文件
   - 区分：已暂存 (M)、未暂存 ( M)、新增 (??)、删除 (D)

3. **显示变更文件列表**（纯文本输出）
   ```
   📋 发现以下变更文件：

   [暂存区]
     M  README.md
     M  src/main.py

   [工作区]
     M  config.yaml
     ?? new_file.py

   共 4 个文件变更
   ```

4. **询问用户处理方式**（使用 `AskUserQuestion`）

   选项设计：
   - **查看部分 diff**：选择要查看 diff 的文件
   - **查看所有 diff**：显示所有文件的变更内容
   - **直接提交所有**：跳过 diff 查看，直接生成提交信息

5. **根据用户选择执行**：

   **A. 选择"查看部分 diff"**：
   - 使用 `AskUserQuestion` 让用户选择要查看的文件（支持多选）
     - 选项：文件分组（如"代码修改"、"文档更新"等）
     - **返回选项**："返回重新选择方式"
   - 对选中的文件执行 `git diff --color=always <file> | cat` 或 `cat <file>` 命令显示内容
   - **重要**：必须使用 `--color=always` 保留颜色，使用管道 `| cat` 来避免 UI 折叠输出
   - **不要用 echo 包装**，直接执行命令输出内容
   - **显示完成后，询问下一步操作**：
     ```
     选项：
       - 继续提交 → 生成提交信息
       - 重新选择文件 → 返回步骤 5a
       - 返回开始 → 返回步骤 4
     ```

   **B. 选择"查看所有 diff"**：
   - 对所有变更文件执行 `git diff --color=always <file> | cat` 或 `cat <file>` 命令
   - **必须使用 `--color=always` 保留颜色，使用管道 `| cat` 来避免 UI 折叠输出**
   - **显示完成后，询问下一步操作**：
     ```
     选项：
       - 继续提交 → 生成提交信息
       - 返回开始 → 返回步骤 4
     ```

   **C. 选择"直接提交所有"**：
   - 分析所有文件的变更
   - 进入下一步

6. **生成提交信息**

   根据步骤1解析的工作项号，生成不同格式的提交信息：
   - **有工作项号**：`#12345 描述内容`
   - **无工作项号**：使用 Conventional Commits 格式 `type(scope): 描述`

7. **最终确认**（使用 `AskUserQuestion`）
   - **确认提交**：执行 `git add <files>` 和 `git commit`
   - **修改提交信息**：重新输入或调整 type/scope/subject/工作项号
   - **返回开始**：返回步骤 4，重新选择处理方式
   - **取消**：告知用户已取消

**重要提示：**
- **diff 显示必须使用 `git diff --color=always <file> | cat` 来保留颜色并避免 UI 折叠**
- diff 显示时注明是暂存区还是工作区的变更
- 文件之间用清晰的分隔线分开（如 `---`）
- **每个询问点都要提供合理的返回选项**

---

## 支持的提交信息规范

| 规范 | 类型示例 | 说明 |
|------|---------|------|
| **Conventional Commits** | feat, fix, docs, style, refactor, test, chore | 最流行的规范 |
| **项目自定义** | 根据项目历史自动学习 | 自动匹配项目风格 |

### Conventional Commits 类型

| 类型 | 说明 | 示例 |
|------|------|------|
| `feat` | 新功能 | feat: 添加用户登录功能 |
| `fix` | 修复 bug | fix: 修复空指针异常 |
| `docs` | 文档变更 | docs: 更新 README |
| `style` | 代码格式（不影响功能） | style: 统一缩进格式 |
| `refactor` | 重构（不是新功能也不是修复） | refactor: 重构配置加载逻辑 |
| `perf` | 性能优化 | perf: 优化数据库查询 |
| `test` | 测试相关 | test: 添加单元测试 |
| `chore` | 构建/工具/辅助变更 | chore: 更新依赖版本 |
| `ci` | CI/CD 配置 | ci: 添加 GitHub Actions |

### 可选的作用域 (scope)

用括号表示：`feat(auth): 添加 OAuth2 登录`

常见作用域：
- 组件名：`feat(button): 添加加载状态`
- 模块名：`fix(api): 修复超时处理`
- 层级：`refactor(controller): 简化验证逻辑`

---

## 工作流程

### 步骤 1: 获取变更信息

@.claude/skills/git-commit/templates/commit-commands.md

### 步骤 2: 显示文件列表并查看 diff（必须执行）

@.claude/skills/git-commit/templates/file-list-and-diff.md

### 步骤 3: 分析变更内容

1. **识别变更类型**
   - 添加新功能 → `feat`
   - 修复 Bug → `fix`
   - 重构代码 → `refactor`
   - 更新文档 → `docs`
   - 修改测试 → `test`
   - 格式调整 → `style`
   - 性能优化 → `perf`
   - 构建变更 → `chore` / `ci`

2. **识别作用域**
   - 查看变更文件路径
   - 识别涉及的模块/组件
   - 确定合适的作用域名称

3. **生成简洁描述**
   - 使用祈使句（"添加"而非"添加了"）
   - 不超过 50 字符
   - 说明"做了什么"而非"为什么"

### 步骤 4: 学习项目风格

分析最近的提交历史，匹配项目的 commit message 风格：
- 是否使用作用域
- 使用中文还是英文
- 描述的详细程度

### 步骤 5: 生成提交信息

**提交信息格式**（固定格式，必须有工作项号）：

```
#<工作项号> <描述>

<body>
```

**简洁版**：
```
#12345 修复登录时 token 未正确清除的问题
```

**详细版**：
```
#12345 添加批量查询接口

新增 /api/batch 端点，支持一次性查询多条记录

- 添加 BatchRequest 请求体
- 添加查询结果缓存
- 更新 API 文档
```

**注意事项**：
- 描述部分使用祈使句（"添加"而非"添加了"）
- 描述尽量简洁，不超过 50 字符
- 详细说明放在 body 部分

---

## 提交信息模板

@.claude/skills/git-commit/templates/commit-message-templates.md

---

## 调用方式

```bash
# 基本格式（必须提供工作项号）
/commit #12345

# 工作项号 + 提交类型
/commit #12345 feat
/commit #12345 fix

# 工作项号 + 完整格式
/commit #12345 fix: 修复登录问题
```

**参数解析规则**：
1. **必须提供工作项号**（第一个参数以 `#` 开头）
2. 其他参数可选，按 type/scope/subject 解析
3. 示例：
   - `/commit #12345` → 工作项号 12345，type/scope/subject 自动分析
   - `/commit #12345 feat` → 工作项号 12345，type 为 feat
   - `/commit #12345 fix(auth)` → 工作项号 12345，type 为 fix，scope 为 auth
   - `/commit feat` → **错误**：缺少工作项号，无法提交

**错误提示**：
```
❌ 错误：必须提供 TFS 工作项号
正确格式：/commit #12345
```

---

## 示例

@.claude/skills/git-commit/templates/commit-examples.md

---

## 返回上一步功能

### 设计原则

在关键询问点提供返回选项，让用户可以灵活调整选择，避免因一次误操作而需要重新开始整个流程。

### 返回节点与选项

| 当前步骤 | 询问问题 | 返回选项 | 返回目标 |
|---------|---------|---------|---------|
| **步骤 5a** | 选择要查看的文件 | "返回重新选择方式" | 步骤 4 |
| **步骤 5b (部分 diff)** | diff 查看完成 | "重新选择文件" | 步骤 5a |
| **步骤 5b (部分 diff)** | diff 查看完成 | "返回开始" | 步骤 4 |
| **步骤 5b (所有 diff)** | diff 查看完成 | "返回开始" | 步骤 4 |
| **步骤 7** | 确认提交 | "修改提交信息" | 重新生成提交信息 |
| **步骤 7** | 确认提交 | "返回开始" | 步骤 4 |

### 实现规范

#### 1. 选择文件时（步骤 5a）

```python
AskUserQuestion(
    questions=[{
        "question": "选择要查看 diff 的文件组：",
        "header": "选择文件",
        "options": [
            {"label": "代码修改", "description": "src/ 下的文件变更"},
            {"label": "文档更新", "description": "docs/ 下的文件变更"},
            {"label": "配置文件", "description": "配置相关变更"},
            {"label": "返回重新选择方式", "description": "返回处理方式选择"}
        ],
        "multiSelect": True
    }]
)
```

#### 2. diff 查看完成后（步骤 5b）

```python
# 查看部分 diff 后
AskUserQuestion(
    questions=[{
        "question": "已查看 diff，请选择下一步：",
        "header": "下一步",
        "options": [
            {"label": "继续提交", "description": "生成提交信息并确认"},
            {"label": "重新选择文件", "description": "返回重新选择要查看的文件"},
            {"label": "返回开始", "description": "返回处理方式选择"}
        ],
        "multiSelect": False
    }]
)

# 查看所有 diff 后
AskUserQuestion(
    questions=[{
        "question": "已查看所有 diff，请选择下一步：",
        "header": "下一步",
        "options": [
            {"label": "继续提交", "description": "生成提交信息并确认"},
            {"label": "返回开始", "description": "返回处理方式选择"}
        ],
        "multiSelect": False
    }]
)
```

#### 3. 最终确认时（步骤 7）

```python
AskUserQuestion(
    questions=[{
        "question": "是否使用此提交信息创建提交？",
        "header": "确认提交",
        "options": [
            {"label": "确认提交", "description": "执行 git commit"},
            {"label": "修改提交信息", "description": "调整 type/scope/description/工作项号"},
            {"label": "返回开始", "description": "重新选择处理方式"},
            {"label": "取消", "description": "跳过提交"}
        ],
        "multiSelect": False
    }]
)
```

### 实现建议

#### 0. 解析命令参数（步骤 1）

```python
def parse_args(args):
    """
    解析命令参数，提取工作项号和 type/scope/subject

    Args:
        args: 命令参数列表

    Returns:
        tuple: (work_item_id, commit_type, scope, subject)

    Raises:
        ValueError: 如果没有提供工作项号

    Examples:
        parse_args(["#12345"]) → ("12345", None, None, None)
        parse_args(["#12345", "feat"]) → ("12345", "feat", None, None)
        parse_args(["#12345", "fix(auth)"]) → ("12345", "fix", "auth", None)
        parse_args(["feat"]) → ValueError: 必须提供工作项号
    """
    work_item_id = None
    remaining_args = args[:]

    # 检查第一个参数是否为工作项号（以 # 开头）
    if args and args[0].startswith("#"):
        work_item_id = args[0][1:]  # 去掉 # 符号
        remaining_args = args[1:]

    # **验证工作项号**：必须提供
    if not work_item_id:
        raise ValueError(
            "❌ 错误：必须提供 TFS 工作项号\n"
            "正确格式：/commit #12345\n\n"
            "如不需要关联工作项，请联系管理员调整配置。"
        )

    # 解析剩余参数为 type/scope/subject
    commit_type, scope, subject = parse_conventional_commits(remaining_args)

    return work_item_id, commit_type, scope, subject

def parse_conventional_commits(args):
    """解析 Conventional Commits 格式的参数"""
    if not args:
        return None, None, None

    # 合并所有参数
    combined = " ".join(args)

    # 解析 type(scope): subject 格式
    import re
    pattern = r"^(\w+)(?:\(([^)]+)\))?(?::\s*(.+))?$"
    match = re.match(pattern, combined)

    if match:
        return match.group(1), match.group(2), match.group(3)
    else:
        # 如果不匹配格式，假设整个字符串是 type
        return combined, None, None
```

#### 显示 diff（步骤 5b）

**重要：必须使用 `--color=always` 保留颜色，使用 `| cat` 避免 UI 折叠！**

```python
def show_diff(files):
    """
    显示文件的 diff 内容（必须保留颜色）

    Args:
        files: 要查看的文件列表
    """
    for file in files:
        # 判断文件状态
        status = get_file_status(file)

        print(f"\n--- {file} ({status}) ---\n")

        if status == "新增":
            # 新增文件使用 cat
            bash_command = f"cat {file}"
        elif status == "已暂存":
            # 已暂存文件使用 git diff --cached
            bash_command = f"git diff --cached --color=always {file} | cat"
        else:
            # 未暂存文件使用 git diff
            bash_command = f"git diff --color=always {file} | cat"

        # 直接执行命令输出，不要用 echo 包装
        # 使用 Bash 工具执行，确保颜色正确显示
        Bash(command=bash_command, description=f"显示 {file} 的 diff")

def show_all_diffs():
    """
    显示所有文件的 diff
    """
    for file in get_all_changed_files():
        show_diff([file])

def get_file_status(file):
    """
    获取文件状态

    Returns:
        str: "新增"、"已暂存"、"未暂存"、"已删除"
    """
    # 执行 git status --porcelain 判断文件状态
    result = Bash(command="git status --porcelain", description="获取文件状态")

    for line in result.splitlines():
        status_code, filepath = line[:2], line[3:]
        if filepath == file:
            if status_code == "??":
                return "新增"
            elif status_code[0] in ["M", "A", "D"]:
                return "已暂存"
            elif status_code[1] in ["M", "D"]:
                return "未暂存"
            elif status_code == "D " or status_code == " D":
                return "已删除"

    return "未知"
```

#### 嵌套循环实现返回功能

```python
# 步骤 1: 解析命令参数（必须包含工作项号）
try:
    work_item_id, commit_type, scope, subject = parse_args(args)
except ValueError as e:
    # 没有提供工作项号，直接返回错误
    print(str(e))
    return  # 结束执行

# 外层循环：处理方式选择
while True:
    action = ask_action()  # 步骤 4

    if action == "view_partial":
        # 中层循环：文件选择
        while True:
            files = ask_files()  # 步骤 5a
            if files == "back":
                break  # 返回步骤 4

            # 内层循环：diff 查看后
            while True:
                show_diff(files)  # 步骤 5b
                next_step = ask_next(["继续", "重新选择文件", "返回开始"])

                if next_step == "继续":
                    generate_commit(work_item_id, commit_type, scope, subject)  # 步骤 6
                    final_confirm()    # 步骤 7
                    return  # 完成
                elif next_step == "重新选择文件":
                    break  # 返回步骤 5a
                else:  # 返回开始
                    break 2  # 跳出两层循环，返回步骤 4

    elif action == "view_all":
        show_all_diffs()
        next_step = ask_next(["继续", "返回开始"])
        if next_step == "继续":
            generate_commit(work_item_id, commit_type, scope, subject)  # 步骤 6
            final_confirm()  # 步骤 7
            return
        # 否则继续循环，返回步骤 4

    else:  # 直接提交
        generate_commit(work_item_id, commit_type, scope, subject)  # 步骤 6
        final_confirm()  # 步骤 7
        return
```

#### 生成提交信息（步骤 6）

```python
def generate_commit(work_item_id, commit_type, scope, subject):
    """
    根据参数生成提交信息

    注意：work_item_id 必须提供（已在步骤 1 验证）
    """
    # 分析代码变更，获取默认值
    if not subject:
        subject = analyze_subject()  # 自动生成描述

    # commit_type 和 scope 只用于辅助分析，不出现在最终提交信息中
    # 最终格式固定为：#<工作项号> <描述>

    commit_message = f"#{work_item_id} {subject}"

    # 添加详细说明
    body = generate_body()
    if body:
        commit_message += f"\n\n{body}"

    return commit_message
```

### 用户体验要点

1. **清晰的选项描述**：每个返回选项都要说明会返回到哪里
2. **保持上下文**：返回时尽量保留用户之前的选择
3. **避免死循环**：提供明确的"取消"或"确认"出口
4. **视觉分隔**：返回选项放在最后，与其他选项用空行分隔

---

## 注意事项

@.claude/skills/git-commit/templates/commit-guidelines.md
