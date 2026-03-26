# Lan Clipboard Sync

局域网剪切板同步工具，用于两台电脑之间自动同步剪切板内容。

## 安装

```bash
# 克隆仓库
git clone https://github.com/kaikai882/lan-clipboard-sync.git
cd lan-clipboard-sync

# 创建虚拟环境 (推荐使用 uv)
uv venv
source .venv/bin/activate  # Linux/macOS
# 或 .venv\Scripts\activate  # Windows

# 安装依赖
pip install pyperclip requests

# Linux X11 需要安装 xclip
sudo apt-get install xclip
```

## 使用

**电脑A (192.168.1.1):**
```bash
python lan-clipboard-sync.py 192.168.1.2
```

**电脑B (192.168.1.2):**
```bash
python lan-clipboard-sync.py 192.168.1.1
```

## 一键启动

```bash
# 启动
./start-clipboard-sync.sh [对方IP]

# 停止
./stop-clipboard-sync.sh

# 查看日志
tail -f /tmp/clipboard-sync.log
```

## 特点

- 双向同步
- 自动去重
- 后台运行
- 跨平台 (Linux/Windows/macOS)

## License

MIT
