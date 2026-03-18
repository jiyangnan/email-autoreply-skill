#!/bin/bash
# QQ邮箱自动回复服务保活脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/qq_email_autoreply.py"
LOG_FILE="$SCRIPT_DIR/email_autoreply.log"
PID_FILE="$SCRIPT_DIR/email_autoreply.pid"

check_running() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            return 0  # 正在运行
        fi
    fi
    return 1  # 未运行
}

start_service() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 启动服务..."
    cd "$SCRIPT_DIR"
    nohup python3 "$PYTHON_SCRIPT" > "$LOG_FILE" 2>&1 &
    echo $! > "$PID_FILE"
    sleep 2
    if check_running; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] 服务已启动 (PID: $(cat $PID_FILE))"
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] 启动失败"
    fi
}

stop_service() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            kill "$PID"
            echo "[$(date '+%Y-%m-%d %H:%M:%S')] 服务已停止"
        fi
        rm -f "$PID_FILE"
    fi
}

restart_service() {
    stop_service
    sleep 1
    start_service
}

status_service() {
    if check_running; then
        PID=$(cat "$PID_FILE")
        echo "服务运行中 (PID: $PID)"
        echo "日志: tail -f $LOG_FILE"
    else
        echo "服务未运行"
    fi
}

case "${1:-start}" in
    start)
        if check_running; then
            echo "服务已经在运行 (PID: $(cat $PID_FILE))"
        else
            start_service
        fi
        ;;
    stop)
        stop_service
        ;;
    restart)
        restart_service
        ;;
    status)
        status_service
        ;;
    *)
        echo "用法: $0 {start|stop|restart|status}"
        exit 1
        ;;
esac
