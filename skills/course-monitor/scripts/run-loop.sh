#!/bin/bash
# 循环运行 cdp-monitor-v8.py，直到所有课程完成或达到最大次数。
set -u
cd "$(dirname "$0")/.."
PROJ="/Users/mac/Claude/20260719-公需课自动学习监控"
SCRIPT="$PROJ/scripts/cdp-monitor-v8.py"
LOG="$PROJ/scripts/loop.log"
MAX_ATTEMPTS=30
ATTEMPT=0

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }

log "=== 循环监控启动 (max=$MAX_ATTEMPTS) ===" > "$LOG"

while [ "$ATTEMPT" -lt "$MAX_ATTEMPTS" ]; do
    ATTEMPT=$((ATTEMPT+1))
    log "--- 第 $ATTEMPT 轮开始 ---"
    python3 "$SCRIPT" >> "$LOG" 2>&1
    log "--- 第 $ATTEMPT 轮结束 (exit=$?) ---"

    # 解析 check-progress 的未完成数量
    REMAIN=$(python3 "$PROJ/scripts/check-progress.py" 2>/dev/null | grep "未完成" | grep -oE '[0-9]+' | head -1)
    if [ -z "$REMAIN" ]; then REMAIN="?"; fi
    log "当前未完成课程数: $REMAIN"

    if [ "$REMAIN" = "0" ]; then
        log "✅ 所有课程已完成！"
        osascript -e 'display notification "所有公需课已完成！" with title "公需课监控"' 2>/dev/null
        break
    fi

    log "尚有 $REMAIN 个未完成，5 秒后进入下一轮..."
    sleep 5
done

log "=== 循环监控结束 (attempts=$ATTEMPT) ==="
