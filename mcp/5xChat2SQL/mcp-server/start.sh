#!/bin/bash
#
# 5xChat2SQL MCP 服务启动脚本
# 依赖：项目内 venv311（Python 3.11，pyodbc 4.0.39 需要 3.11 才能编译）
# 用法：
#   ./start.sh start    启动服务（后台，日志 server.log）
#   ./start.sh stop     停止服务
#   ./start.sh restart  重启服务
#   ./start.sh status   查看运行状态
#   ./start.sh logs     跟踪日志
#
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="$SCRIPT_DIR/venv311"
PID_FILE="$SCRIPT_DIR/server.pid"
LOG_FILE="$SCRIPT_DIR/server.log"
HOST="0.0.0.0"
PORT="8001"
LAUNCH_LABEL="com.agenthub.5xchat2sql"

# ---- 环境检查 ----
if [ ! -d "$VENV_DIR" ]; then
  echo "[ERROR] 未找到 venv311，请先用 Python 3.11 创建并安装依赖："
  echo "    /Users/mac/.hermes/hermes-agent/venv/bin/python3 -m venv venv311"
  echo "    source venv311/bin/activate && pip install -r requirements.txt"
  exit 1
fi

activate_venv() {
  # shellcheck disable=SC1091
  source "$VENV_DIR/bin/activate"
}

is_running() {
  [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null
}

is_launch_job() {
  [ "$(uname -s)" = "Darwin" ] && \
    launchctl print "gui/$(id -u)/$LAUNCH_LABEL" >/dev/null 2>&1
}

start_service() {
  if is_running; then
    echo "[WARN] 服务已在运行 (PID $(cat "$PID_FILE"))"
    return 0
  fi
  echo "[INFO] 启动 5xChat2SQL MCP 服务 -> http://$HOST:$PORT  (日志: $LOG_FILE)"
  if [ "$(uname -s)" = "Darwin" ]; then
    if is_launch_job; then
      launchctl kickstart -k "gui/$(id -u)/$LAUNCH_LABEL"
    else
      launchctl submit -l "$LAUNCH_LABEL" -- /bin/zsh -lc \
        "cd '$SCRIPT_DIR' && exec '$VENV_DIR/bin/python' -m uvicorn main:app --host '$HOST' --port '$PORT' >> '$LOG_FILE' 2>&1"
    fi
  else
    activate_venv
    nohup python -m uvicorn main:app --host "$HOST" --port "$PORT" \
      > "$LOG_FILE" 2>&1 < /dev/null &
    disown "$!" 2>/dev/null || true
  fi
  # 真实探测端口就绪（最多 15s），而非固定 sleep
  for _ in $(seq 1 15); do
    if lsof -iTCP:"$PORT" -sTCP:LISTEN -n -P >/dev/null 2>&1; then break; fi
    sleep 1
  done
  UVPID="$(lsof -tiTCP:"$PORT" -sTCP:LISTEN | head -1)"
  if [ -n "$UVPID" ]; then
    echo "$UVPID" > "$PID_FILE"
    echo "[OK] 已启动 (PID $UVPID) 端口 $PORT 已监听"
  else
    echo "[FAIL] 启动失败或端口未监听，请查看日志: $LOG_FILE"
    tail -n 25 "$LOG_FILE"
    rm -f "$PID_FILE"
    exit 1
  fi
}

stop_service() {
  if ! is_running; then
    echo "[INFO] 服务未运行"
    rm -f "$PID_FILE"
    if is_launch_job; then
      launchctl remove "$LAUNCH_LABEL"
    fi
    return 0
  fi
  PID="$(cat "$PID_FILE")"
  echo "[INFO] 停止服务 (PID $PID) ..."
  if is_launch_job; then
    launchctl remove "$LAUNCH_LABEL"
  fi
  kill "$PID" 2>/dev/null || true
  for _ in $(seq 1 10); do
    kill -0 "$PID" 2>/dev/null || break
    sleep 1
  done
  if kill -0 "$PID" 2>/dev/null; then
    echo "[WARN] 未在 10s 内退出，强制终止"
    kill -9 "$PID" 2>/dev/null || true
  fi
  rm -f "$PID_FILE"
  echo "[OK] 已停止"
}

case "${1:-start}" in
  start)   start_service ;;
  stop)    stop_service ;;
  restart) stop_service; start_service ;;
  status)
    if is_running; then
      echo "[RUNNING] PID $(cat "$PID_FILE")  http://$HOST:$PORT"
    else
      echo "[STOPPED]"
    fi
    ;;
  logs)    tail -f "$LOG_FILE" ;;
  *)       echo "用法: $0 {start|stop|restart|status|logs}"; exit 1 ;;
esac
