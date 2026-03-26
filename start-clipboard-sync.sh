#!/bin/bash
# 局域网剪切板同步 - 一键启动脚本
# 用法: ./start-clipboard-sync.sh [对方IP]

PEER_IP="${1:-192.168.123.123}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="/tmp/clipboard-sync.log"
PID_FILE="/tmp/clipboard-sync.pid"
PORT=19527

# 检查端口是否被占用
if lsof -i :$PORT > /dev/null 2>&1; then
    echo "端口 $PORT 已被占用，正在清理旧进程..."
    pkill -f "lan-clipboard-sync.py"
    sleep 1
fi

# 检查是否已运行
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p "$OLD_PID" > /dev/null 2>&1; then
        echo "剪切板同步已在运行 (PID: $OLD_PID)"
        exit 0
    fi
fi

# 进入脚本目录
cd "$SCRIPT_DIR"

# 激活 uv 虚拟环境
if [ -d ".venv" ]; then
    source .venv/bin/activate
else
    echo "错误: 未找到虚拟环境 .venv"
    exit 1
fi

# 启动
echo "启动剪切板同步..."
echo "对方 IP: $PEER_IP"
echo "日志文件: $LOG_FILE"

nohup python3 "$SCRIPT_DIR/lan-clipboard-sync.py" "$PEER_IP" > "$LOG_FILE" 2>&1 &
echo $! > "$PID_FILE"

sleep 1
if ps -p $(cat "$PID_FILE") > /dev/null 2>&1; then
    echo "✓ 启动成功 (PID: $(cat $PID_FILE))"
    echo ""
    echo "查看日志: tail -f $LOG_FILE"
    echo "停止服务: ~/utils/stop-clipboard-sync.sh"
else
    echo "✗ 启动失败，查看日志: cat $LOG_FILE"
fi