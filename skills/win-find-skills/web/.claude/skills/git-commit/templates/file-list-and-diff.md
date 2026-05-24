### 步骤 2: 显示文件列表并查看 diff（必须执行）

#### 2.1 获取并显示文件列表

首先执行 `git status --short` 获取变更文件，然后向用户展示：

```
---
## 变更文件列表

以下文件将要提交：

M  README.md                      (+251, -66 行)
A  .claude/SKILL_SPEC.md          (新建)

图例:
  M = 修改 Modified    A = 新增 Added
  D = 删除 Deleted     R = 重命名 Renamed
  ?? = 未跟踪 Untracked
---
```

#### 2.2 询问用户是否查看 diff

**必须**使用 `AskUserQuestion` 工具：

```python
AskUserQuestion(
    questions=[{
        "question": "是否查看详细的代码变更 diff？",
        "header": "查看 Diff",
        "options": [
            {
                "label": "查看 diff",
                "description": "显示每个文件的详细变更内容"
            },
            {
                "label": "跳过",
                "description": "直接生成提交信息"
            }
        ],
        "multiSelect": False
    }]
)
```

#### 2.3 根据用户选择执行

| 用户选择 | 执行操作 |
|---------|---------|
| **查看 diff** | 使用 `Bash` 执行 `git diff --color=always | cat`，显示详细变更 |
| **跳过** | 直接进入步骤 3，生成提交信息 |

#### 显示 diff 的命令

**重要：必须使用 `--color=always` 保留颜色，使用管道 `| cat` 来避免 UI 折叠输出！**

```bash
# 查看所有变更（包含已暂存和未暂存）- 使用 | cat 避免折叠
git diff --color=always | cat
git diff --cached --color=always | cat

# 或使用统一视图
git diff HEAD --color=always | cat

# 查看单个文件
git diff --color=always <file> | cat

# 显示统计信息
git diff --stat --color=always | cat
```
