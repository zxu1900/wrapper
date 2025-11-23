#!/bin/bash

echo "🚀 启动n8n工作流完整服务栈"
echo "==============================="

# 检查Docker和GPU支持
echo "🔍 检查系统环境..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

if ! command -v nvidia-smi &> /dev/null; then
    echo "❌ NVIDIA驱动未安装，请先安装GPU驱动"
    exit 1
fi

# 检查GPU是否可用
if ! nvidia-smi &> /dev/null; then
    echo "❌ GPU不可用，请检查驱动安装"
    exit 1
fi

echo "✅ Docker: $(docker --version)"
echo "✅ GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader,nounits | head -1)"

# 检查nvidia-container-toolkit
if ! command -v nvidia-container-runtime &> /dev/null; then
    echo "⚠️  nvidia-container-toolkit未安装，正在安装..."
    ./fix_gpu_support.sh
fi

# 检查和设置ComfyUI目录
echo "📁 检查ComfyUI目录结构..."
COMFYUI_BASE="/home/frankyxu/Code/ComfyUI"
if [ ! -d "$COMFYUI_BASE" ]; then
    echo "❌ ComfyUI基础目录不存在: $COMFYUI_BASE"
    echo "请确认ComfyUI已正确安装到该路径"
    exit 1
fi

# 运行目录设置脚本
if [ -f "./setup_comfyui_directories.sh" ]; then
    echo "🔧 运行ComfyUI目录设置..."
    chmod +x ./setup_comfyui_directories.sh
    ./setup_comfyui_directories.sh
else
    # 手动创建必要目录
    echo "📁 创建必要目录..."
    mkdir -p "$COMFYUI_BASE"/{models,output,input,user,custom_nodes}
    mkdir -p output/{videos,audio,logs}
fi

# 创建n8n数据卷（如果不存在）
if ! docker volume ls | grep -q n8n_data; then
    echo "📦 创建n8n数据卷..."
    docker volume create n8n_data
fi

# 构建服务镜像
echo "🔨 构建服务镜像..."
docker-compose build comfyui_api fusion_api

# 启动所有服务
echo "🚀 启动所有服务..."
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "📊 检查服务状态..."
docker-compose ps

echo ""
echo "🎉 服务启动完成！"
echo "================================"
echo "📱 服务地址："
echo "  - n8n工作流: http://localhost:5678"
echo "  - ComfyUI: http://localhost:8188"
echo "  - ComfyUI API: http://localhost:8001"
echo "  - 融合API: http://localhost:8002"
echo ""
echo "🔧 管理命令："
echo "  - 查看日志: docker-compose logs -f [服务名]"
echo "  - 停止服务: docker-compose down"
echo "  - 重启服务: docker-compose restart [服务名]"
echo ""
echo "📋 下一步："
echo "1. 导入工作流: workflows/n8n_workflow_simple_loop.json"
echo "2. 测试API连接"
echo "3. 开始创建故事视频！" 