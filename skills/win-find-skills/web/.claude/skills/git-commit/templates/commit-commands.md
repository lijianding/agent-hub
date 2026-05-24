## Git 信息收集命令

执行以下命令获取变更信息：

```bash
# 获取暂存区状态
git status --short

# 获取暂存的变更（统计）
git diff --cached --stat

# 获取暂存的变更（详细内容）
git diff --cached --unified=3

# 获取当前分支
git branch --show-current

# 获取最近的提交历史（用于学习项目风格）
git log --oneline -10
```
