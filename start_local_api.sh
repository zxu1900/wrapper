#!/bin/bash

echo "🚀 启动本地ComfyUI API服务器..."

# 激活conda环境
echo "🔧 激活conda环境: flask"
if command -v conda &> /dev/null; then
    eval "$(conda shell.bash hook)"
    conda activate flask
    if [ $? -eq 0 ]; then
        echo "✅ conda环境 flask 激活成功"
    else
        echo "⚠️  conda环境 flask 激活失败，使用系统Python"
    fi
else
    echo "⚠️  conda未找到，使用系统Python"
fi

# 检查ComfyUI是否运行
if ! curl -s http://127.0.0.1:8188/ > /dev/null; then
    echo "❌ ComfyUI服务未运行，请先启动ComfyUI"
    echo "请在ComfyUI目录运行: python main.py"
    exit 1
fi

echo "✅ ComfyUI服务正在运行"

# 检查Python依赖
if ! python3 -c "import flask, requests" 2>/dev/null; then
    echo "📦 安装Python依赖..."
    pip install flask requests
fi

# 启动本地API服务器
echo "🔧 启动本地API服务..."
echo "ComfyUI API包装器: http://127.0.0.1:8001"
echo "Fusion服务: http://127.0.0.1:8002"
echo "按Ctrl+C停止所有服务"
echo ""

cd "$(dirname "$0")"

# 创建日志目录
mkdir -p output/logs

# 后台启动fusion服务
echo "🎬 启动Fusion服务 (端口8002)..."
nohup python3 src/fusion/fusion_server.py > output/logs/fusion_server.log 2>&1 &
FUSION_PID=$!
echo "Fusion服务PID: $FUSION_PID"

# 等待fusion服务启动
sleep 3

# 检查fusion服务是否启动成功
if curl -s http://127.0.0.1:8002/health > /dev/null; then
    echo "✅ Fusion服务启动成功"
else
    echo "⚠️  Fusion服务可能启动失败，请检查日志: output/logs/fusion_server.log"
fi

# 创建清理函数
cleanup() {
    echo ""
    echo "🛑 正在停止服务..."
    if [ ! -z "$FUSION_PID" ]; then
        kill $FUSION_PID 2>/dev/null
        echo "✅ Fusion服务已停止"
    fi
    exit 0
}

# 设置信号处理
trap cleanup SIGINT SIGTERM

echo "🔧 启动ComfyUI API包装器 (端口8001)..."
echo "日志输出:"
echo "- ComfyUI API: 控制台输出"
echo "- Fusion服务: output/logs/fusion_server.log"
echo ""

# 前台启动ComfyUI API包装器
python3 src/comfyui/local_api_server.py 