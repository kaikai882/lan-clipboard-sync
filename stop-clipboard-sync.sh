#!/bin/bash
# 停止剪切板同步

PID_FILE="/tmp/clipboard-sync.pid"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        kill "$PID"
        rm -f "$PID_FILE"
        echo "✓ 已停止剪切板同步 (PID: $PID)"
    else
        rm -f "$PID_FILE"
        echo "进程已不存在，清理 PID 文件"
    fi
else
    echo "剪切板同步未运行"
fi