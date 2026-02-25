#!/bin/bash
# 安装抖音文字稿提取的依赖

set -e

echo "🔧 安装抖音文字稿提取依赖..."

# 检查 ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "📦 安装 ffmpeg..."
    if command -v brew &> /dev/null; then
        brew install ffmpeg
    else
        echo "❌ 请手动安装 ffmpeg: https://ffmpeg.org/download.html"
        exit 1
    fi
else
    echo "✅ ffmpeg 已安装"
fi

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 需要 Python 3"
    exit 1
fi

# 创建虚拟环境并安装 faster-whisper
VENV_DIR="$HOME/.openclaw/venvs/douyin-transcript"
echo "📦 创建 Python 虚拟环境..."
mkdir -p "$VENV_DIR"
python3 -m venv "$VENV_DIR"

# 激活并安装
echo "📦 安装 faster-whisper..."
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install faster-whisper

echo ""
echo "✅ 安装完成！"
echo ""
echo "使用方法:"
echo "  source $VENV_DIR/bin/activate"
echo "  python3 ~/.openclaw/scripts/douyin-transcript.py '抖音分享链接'"
