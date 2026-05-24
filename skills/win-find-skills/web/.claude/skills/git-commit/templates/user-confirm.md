### 步骤 5: 用户确认并提交（⚠️ 必须执行）

**重要**：生成提交信息后，**必须**执行用户确认步骤，不得跳过！

#### 5.1 显示生成的提交信息

使用 Markdown 代码块格式显示：

```
---
## Commit Message

docs: 完善 README，突出 47 条审查规则和扫描模式特性

主要更新：
- 新增审查规则体系章节
- 新增命令使用文档
- 新增输出格式说明
---
```

#### 5.2 使用 AskUserQuestion 工具确认

**必须**调用以下工具：

```python
AskUserQuestion(
    questions=[{
        "question": "是否使用此提交信息创建提交？",
        "header": "确认提交",
        "options": [
            {
                "label": "确认提交",
                "description": "使用生成的提交信息执行 git commit"
            },
            {
                "label": "取消",
                "description": "跳过提交，暂不创建提交"
            }
        ],
        "multiSelect": False
    }]
)
```

#### 5.3 根据用户选择执行操作

| 用户选择 | 执行操作 |
|---------|---------|
| **确认提交** | 1. `git add <files>` <br> 2. `git commit -m "..."`（使用 HEREDOC 格式）<br> 3. `git status` 验证 |
| **取消** | 告知用户"已取消提交，未创建 git commit" |

#### HEREDOC 格式模板（用于多行提交信息）

```bash
git add <files> && git commit -m "$(cat <<'EOF'
<type>(<scope>): <subject>

<body>
EOF
)"
```

**示例**：

```bash
# 单行提交信息
git add README.md && git commit -m "docs: 更新安装说明"

# 多行提交信息
git add README.md && git commit -m "$(cat <<'EOF'
docs: 完善 README，突出 47 条审查规则和扫描模式特性

主要更新：
- 新增审查规则体系章节
- 新增命令使用文档
- 新增输出格式说明
EOF
)"
```

#### 检查清单

执行提交前确认：

- [ ] 已使用 AskUserQuestion 工具询问用户
- [ ] 已等待用户响应
- [ ] 用户确认后才执行 git commit
- [ ] 使用 HEREDOC 格式（多行提交信息）
- [ ] 提交后运行 git status 验证
