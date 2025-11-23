#!/bin/bash

echo "🧪 测试ComfyUI Docker配置"
echo "========================="

echo "📋 检查Docker配置..."

# 检查Docker是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker服务未运行"
    exit 1
fi

echo "✅ Docker服务运行正常"

# 检查ComfyUI镜像是否存在
if ! docker images | grep -q "comfyui"; then
    echo "❌ ComfyUI镜像不存在"
    echo "请先构建ComfyUI镜像"
    exit 1
fi

echo "✅ ComfyUI镜像存在"

# 检查目录映射
COMFYUI_BASE="/home/frankyxu/Code/ComfyUI"
echo ""
echo "🗂️  检查目录映射..."

REQUIRED_DIRS=(
    "$COMFYUI_BASE/models"
    "$COMFYUI_BASE/output"
    "$COMFYUI_BASE/input"
    "$COMFYUI_BASE/user"
)

for dir in "${REQUIRED_DIRS[@]}"; do
    if [ ! -d "$dir" ]; then
        echo "❌ 目录不存在: $dir"
        echo "请运行: ./setup_comfyui_directories.sh"
        exit 1
    else
        echo "✅ 目录存在: $dir"
    fi
done

echo ""
echo "🚀 启动ComfyUI容器测试..."

# 停止现有容器（如果存在）
docker stop comfyui 2>/dev/null || true
docker rm comfyui 2>/dev/null || true

# 启动ComfyUI容器
echo "启动ComfyUI容器..."
docker run -d \
    --name comfyui_test \
    --runtime nvidia \
    -p 8188:8188 \
    -v "$COMFYUI_BASE/models:/workspace/ComfyUI/models" \
    -v "$COMFYUI_BASE/output:/workspace/ComfyUI/output" \
    -v "$COMFYUI_BASE/input:/workspace/ComfyUI/input" \
    -v "$COMFYUI_BASE/user:/workspace/ComfyUI/user" \
    -e NVIDIA_VISIBLE_DEVICES=all \
    -e NVIDIA_DRIVER_CAPABILITIES=compute,utility \
    -w /workspace/ComfyUI \
    comfyui:latest \
    python main.py --dont-print-server --listen 0.0.0.0 --lowvram

if [ $? -eq 0 ]; then
    echo "✅ ComfyUI容器启动成功"
else
    echo "❌ ComfyUI容器启动失败"
    exit 1
fi

echo ""
echo "⏳ 等待ComfyUI启动..."
sleep 10

# 检查容器状态
echo "📊 容器状态:"
docker ps --filter "name=comfyui_test" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "📋 容器日志 (最后20行):"
docker logs comfyui_test --tail 20

echo ""
echo "🌐 测试Web接口连接..."

# 测试HTTP连接
for i in {1..30}; do
    if curl -s http://localhost:8188 > /dev/null 2>&1; then
        echo "✅ ComfyUI Web界面可访问: http://localhost:8188"
        break
    else
        echo "⏳ 等待ComfyUI启动... ($i/30)"
        sleep 2
    fi
    
    if [ $i -eq 30 ]; then
        echo "❌ ComfyUI Web界面无法访问"
        echo "查看详细日志:"
        docker logs comfyui_test
    fi
done

# 测试API端点
echo ""
echo "🔌 测试API端点..."
if curl -s http://localhost:8188/system_stats > /dev/null 2>&1; then
    echo "✅ ComfyUI API可访问"
    echo "📊 系统状态:"
    curl -s http://localhost:8188/system_stats | python3 -m json.tool 2>/dev/null || echo "API响应获取成功"
else
    echo "⚠️  ComfyUI API可能还未完全启动"
fi

echo ""
echo "🎮 测试GPU访问..."
docker exec comfyui_test nvidia-smi 2>/dev/null && echo "✅ GPU可访问" || echo "❌ GPU不可访问"

echo ""
echo "📁 测试目录映射..."
docker exec comfyui_test ls -la /workspace/ComfyUI/models 2>/dev/null && echo "✅ models目录映射正常" || echo "❌ models目录映射失败"
docker exec comfyui_test ls -la /workspace/ComfyUI/output 2>/dev/null && echo "✅ output目录映射正常" || echo "❌ output目录映射失败"

echo ""
echo "🔄 清理测试容器..."
docker stop comfyui_test
docker rm comfyui_test

echo ""
echo "✅ ComfyUI Docker配置测试完成！"
echo "================================"
echo "🚀 如果测试通过，可以使用以下命令启动完整服务:"
echo "   docker-compose up comfyui"
echo ""
echo "🌐 访问地址:"
echo "   ComfyUI Web UI: http://localhost:8188"
echo "   从其他容器访问: http://comfyui:8188" 