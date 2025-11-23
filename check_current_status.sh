#!/bin/bash

echo "📊 n8n ComfyUI项目当前状态检查"
echo "============================="

echo ""
echo "🎮 NVIDIA GPU状态："
echo "==================="
if command -v nvidia-smi &> /dev/null; then
    echo "✅ nvidia-smi 可用"
    if nvidia-smi > /dev/null 2>&1; then
        echo "✅ NVIDIA驱动正常"
        nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
    else
        echo "❌ NVIDIA驱动有问题"
        echo "错误信息："
        nvidia-smi 2>&1 | head -3
        echo ""
        echo "🔧 修复方法: ./fix_nvidia_driver.sh"
    fi
else
    echo "❌ nvidia-smi 不可用"
fi

echo ""
echo "🐳 Docker状态："
echo "==============="
if command -v docker &> /dev/null; then
    echo "✅ Docker 已安装: $(docker --version)"
    
    if docker info > /dev/null 2>&1; then
        echo "✅ Docker 服务运行中"
        
        # 检查GPU支持
        if docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi > /dev/null 2>&1; then
            echo "✅ Docker GPU支持正常"
        else
            echo "❌ Docker GPU支持有问题"
            echo "🔧 修复方法: ./fix_gpu_support.sh"
        fi
        
        # 检查容器状态
        echo ""
        echo "📦 容器状态："
        if docker ps -q | wc -l | grep -q "0"; then
            echo "⚠️  没有运行中的容器"
        else
            docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
        fi
        
        # 检查数据卷
        echo ""
        echo "💾 数据卷："
        if docker volume ls | grep -q n8n_data; then
            echo "✅ n8n_data 卷存在"
        else
            echo "⚠️  n8n_data 卷不存在"
        fi
        
    else
        echo "❌ Docker 服务未运行"
        echo "🔧 启动方法: sudo systemctl start docker"
    fi
else
    echo "❌ Docker 未安装"
fi

echo ""
echo "📁 项目文件状态："
echo "================="

# 检查关键文件
FILES=(
    "docker-compose.yml:Docker服务配置"
    "workflows/n8n_workflow_simple_loop.json:修复后的工作流"
    "src/comfyui/local_api_server.py:ComfyUI API服务"
    "fix_nvidia_driver.sh:NVIDIA修复脚本"
    "start_all_services.sh:服务启动脚本"
)

for item in "${FILES[@]}"; do
    file="${item%%:*}"
    desc="${item##*:}"
    if [ -f "$file" ]; then
        echo "✅ $desc"
    else
        echo "❌ $desc (文件不存在: $file)"
    fi
done

echo ""
echo "🚀 下一步建议："
echo "==============="

if ! nvidia-smi > /dev/null 2>&1; then
    echo "1. 🔧 修复NVIDIA驱动: ./fix_nvidia_driver.sh"
    echo "2. 或者重启系统: sudo reboot"
elif ! docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi > /dev/null 2>&1; then
    echo "1. 🔧 修复Docker GPU支持: ./fix_gpu_support.sh"
else
    echo "1. ✅ 系统状态良好，可以启动服务"
    echo "2. 🚀 启动服务: ./start_all_services.sh"
    echo "3. 📋 导入工作流: workflows/n8n_workflow_simple_loop.json"
fi

echo ""
echo "📦 迁移包已准备就绪："
ls -la n8n_comfyui_migration_*.tar.gz 2>/dev/null || echo "⚠️  迁移包未找到，运行 ./pack_for_migration.sh 创建" 