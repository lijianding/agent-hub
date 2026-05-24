#!/bin/bash
# Git 命令集合脚本

# 获取暂存区状态
cmd_status() {
    git status --short
}

# 获取暂存的变更（统计）
cmd_diff_stat() {
    git diff --cached --stat
}

# 获取暂存的变更（详细内容）
cmd_diff_unified() {
    git diff --cached --unified=3
}

# 获取当前分支
cmd_current_branch() {
    git branch --show-current
}

# 获取最近的提交历史
cmd_recent_commits() {
    git log --oneline -10
}

# 执行提交（使用 HEREDOC 格式）
# 用法: cmd_commit "提交信息"
cmd_commit() {
    local commit_msg="$1"
    git commit -m "$(cat <<'EOF'
${commit_msg}
EOF
)"
}
