#!/usr/bin/env python3
"""
局域网剪切板同步工具
用法: python lan-clipboard-sync.py <对方IP> [--port 端口]

示例:
  电脑A (192.168.123.1):  python lan-clipboard-sync.py 192.168.123.2
  电脑B (192.168.123.2):  python lan-clipboard-sync.py 192.168.123.1

依赖: pip install pyperclip requests
"""

import argparse
import hashlib
import json
import sys
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler

import requests
import pyperclip

# 全局配置
PORT = 19527  # 随机端口
PEER_IP = None
PEER_PORT = None
LOCAL_PORT = PORT
LAST_HASH = None
LOCK = threading.Lock()


def get_clipboard_hash(text):
    """计算剪切板内容哈希"""
    return hashlib.md5(text.encode('utf-8', errors='replace')).hexdigest()


def send_to_peer(text):
    """发送剪切板内容到对方"""
    if not PEER_IP:
        return
    
    try:
        data = {"text": text, "hash": get_clipboard_hash(text)}
        requests.post(
            f"http://{PEER_IP}:{PEER_PORT}/clipboard",
            json=data,
            timeout=2
        )
    except Exception as e:
        print(f"[发送失败] {e}")


class ClipboardHandler(BaseHTTPRequestHandler):
    """处理接收到的剪切板数据"""
    
    def do_POST(self):
        if self.path != "/clipboard":
            self.send_error(404)
            return
        
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            data = json.loads(self.rfile.read(content_length).decode('utf-8'))
            text = data.get("text", "")
            received_hash = data.get("hash", "")
            
            with LOCK:
                global LAST_HASH
                # 跳过重复内容
                if received_hash == LAST_HASH:
                    self.send_response(200)
                    self.end_headers()
                    return
                
                LAST_HASH = received_hash
                pyperclip.copy(text)
                print(f"[已同步] {text[:50]}{'...' if len(text) > 50 else ''}")
            
            self.send_response(200)
            self.end_headers()
            
        except Exception as e:
            print(f"[接收错误] {e}")
            self.send_error(500)
    
    def log_message(self, format, *args):
        pass  # 静默日志


def run_server():
    """运行 HTTP 服务器"""
    server = HTTPServer(('0.0.0.0', LOCAL_PORT), ClipboardHandler)
    server.serve_forever()


def watch_clipboard():
    """监听本地剪切板变化"""
    global LAST_HASH
    
    print(f"[监听中] 本地端口 {LOCAL_PORT}, 对方: {PEER_IP}:{PEER_PORT}")
    print("按 Ctrl+C 退出\n")
    
    last_text = ""
    
    while True:
        try:
            text = pyperclip.paste()
            
            if text != last_text:
                last_text = text
                text_hash = get_clipboard_hash(text)
                
                with LOCK:
                    # 如果哈希不同，说明是本地复制（不是接收的）
                    if text_hash != LAST_HASH:
                        LAST_HASH = text_hash
                        print(f"[本地复制] {text[:50]}{'...' if len(text) > 50 else ''}")
                        send_to_peer(text)
            
            time.sleep(0.3)
            
        except Exception as e:
            print(f"[监听错误] {e}")
            time.sleep(1)


def main():
    global PEER_IP, PEER_PORT, LOCAL_PORT
    
    parser = argparse.ArgumentParser(description='局域网剪切板同步')
    parser.add_argument('peer_ip', help='对方电脑的 IP 地址')
    parser.add_argument('--port', type=int, default=PORT, help=f'端口号 (默认: {PORT})')
    args = parser.parse_args()
    
    PEER_IP = args.peer_ip
    PEER_PORT = args.port
    LOCAL_PORT = args.port
    
    print(f"\n{'='*50}")
    print(f"  局域网剪切板同步")
    print(f"{'='*50}")
    print(f"  本机: 0.0.0.0:{LOCAL_PORT}")
    print(f"  对方: {PEER_IP}:{PEER_PORT}")
    print(f"{'='*50}\n")
    
    # 启动服务器线程
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # 主线程监听剪切板
    try:
        watch_clipboard()
    except KeyboardInterrupt:
        print("\n[退出]")


if __name__ == "__main__":
    main()