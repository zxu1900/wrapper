#!/bin/bash

# 启动ComfyUI API服务

echo "🚀 启动ComfyUI API服务"
echo "================================"

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装"
    exit 1
fi

# 检查依赖
echo "📋 检查Python依赖..."
python3 -c "import requests, flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 安装Python依赖..."
    pip3 install requests flask
fi

# 检查ComfyUI工作流文件
if [ ! -f "./comfyui/audio_workflow.json" ]; then
    echo "❌ 音频工作流文件不存在: ./comfyui/audio_workflow.json"
    exit 1
fi

if [ ! -f "./comfyui/video_wan2_2_14B_t2v.json" ]; then
    echo "❌ 视频工作流文件不存在: ./comfyui/video_wan2_2_14B_t2v.json"
    exit 1
fi

# 检查ComfyUI服务是否可用
echo "🔍 检查ComfyUI服务状态..."
if curl -s http://117.50.205.80:8188/ > /dev/null; then
    echo "✅ ComfyUI服务可用"
else
    echo "❌ ComfyUI服务不可用，请检查服务状态"
    exit 1
fi

# 启动API服务
echo "🚀 启动ComfyUI API服务..."
echo "📋 服务地址: http://117.50.205.80:8000"
echo "📋 ComfyUI地址: http://117.50.205.80:8188"
echo ""

python3 comfyui_api_server.py


