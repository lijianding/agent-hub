#!/bin/bash
# Chrome Debug 实例启动脚本
# 用途：启动带远程调试端口的 Chrome，用于 CDP 自动化

PROFILE_DIR="/tmp/chrome-debug-profile"
PORT=9229

echo "========================================"
echo "Chrome Debug 启动器"
echo "========================================"

# 检查是否已有 Chrome 在监听该端口
if curl -s "http://127.0.0.1:$PORT/json/version" > /dev/null 2>&1; then
    echo "✅ Chrome debug 已在运行（端口 $PORT）"
    curl -s "http://127.0.0.1:$PORT/json/version" | python3 -c "import json,sys; d=json.load(sys.stdin); print(f'  Browser: {d[\"Browser\"]}')"
    exit 0
fi

# 检查是否有残留进程
if pgrep -f "remote-debugging-port=$PORT" > /dev/null 2>&1; then
    echo "⚠️  发现残留进程，正在清理..."
    pkill -f "remote-debugging-port=$PORT"
    sleep 2
fi

# 创建独立 profile 目录（避免与日常 Chrome 冲突）
if [ ! -d "$PROFILE_DIR" ]; then
    echo "📁 创建独立 profile 目录: $PROFILE_DIR"
    mkdir -p "$PROFILE_DIR"
fi

echo "🚀 启动 Chrome..."
echo "   端口: $PORT"
echo "   Profile: $PROFILE_DIR"
echo ""

/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
    --remote-debugging-port=$PORT \
    --user-data-dir="$PROFILE_DIR" \
    '--remote-allow-origins=*' &

CHROME_PID=$!
echo "   PID: $CHROME_PID"

# 等待启动
sleep 3

if curl -s "http://127.0.0.1:$PORT/json/version" > /dev/null 2>&1; then
    echo "✅ Chrome debug 启动成功！"
    echo ""
    echo "下一步："
    echo "  1. 在 Chrome 窗口中登录目标课程网站"
    echo "  2. 运行监控脚本: python3 scripts/cdp-monitor-v7.py"
else
    echo "❌ 启动失败，请检查端口 $PORT 是否被占用"
    exit 1
fi
