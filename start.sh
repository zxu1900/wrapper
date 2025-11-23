#!/bin/bash

# N8N Story-to-Video Project 启动脚本

echo "🚀 启动 N8N Story-to-Video Project"
echo "=================================="

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装"
    exit 1
fi

# 检查依赖
echo "📋 检查Python依赖..."
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
fi

# 创建必要目录
mkdir -p output/{videos,audio,logs} temp

# 检查ComfyUI服务状态
echo "🔍 检查ComfyUI服务状态..."
if curl -s http://117.50.205.80:8188/ > /dev/null; then
    echo "✅ ComfyUI服务可用"
else
    echo "❌ ComfyUI服务不可用，请检查远程服务器"
    exit 1
fi

# 启动服务
echo ""
echo "🚀 启动服务..."
echo "==============="

# 启动ComfyUI API服务
echo "📋 启动ComfyUI API服务 (端口 8001)..."
cd src/comfyui
python3 api_server.py &
COMFYUI_PID=$!
cd ../..

# 等待服务启动
sleep 3

# 启动融合服务
echo "📋 启动融合服务 (端口 8002)..."
cd src/fusion
python3 fusion_server.py &
FUSION_PID=$!
cd ../..

echo ""
echo "✅ 服务启动完成!"
echo "================="
echo "📋 ComfyUI API: http://localhost:8001"
echo "📋 融合服务: http://localhost:8002"
echo "📋 ComfyUI界面: http://117.50.205.80:8188"
echo ""
echo "📖 使用说明:"
echo "1. 导入工作流: workflows/n8n_workflow_production.json"
echo "2. 配置N8N服务地址指向上述API"
echo "3. 开始使用故事转视频功能"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待用户中断
trap "echo ''; echo '🛑 停止服务...'; kill $COMFYUI_PID $FUSION_PID 2>/dev/null; exit 0" INT

wait
