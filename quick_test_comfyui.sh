#!/bin/bash

echo "⚡ 快速测试ComfyUI Docker配置"
echo "============================"

# 检查前提条件
echo "🔍 检查前提条件..."

# 检查Docker
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker服务未运行"
    exit 1
fi

# 检查ComfyUI镜像
if ! docker images | grep -q "comfyui.*latest"; then
    echo "❌ ComfyUI镜像不存在"
    echo "请先构建ComfyUI镜像"
    exit 1
fi

echo "✅ Docker和镜像检查通过"

# 停止现有容器
echo ""
echo "🧹 清理现有容器..."
docker-compose -f docker-compose.comfyui-test.yml down 2>/dev/null || true

# 启动ComfyUI测试容器
echo ""
echo "🚀 启动ComfyUI测试容器..."
docker-compose -f docker-compose.comfyui-test.yml up -d

if [ $? -eq 0 ]; then
    echo "✅ ComfyUI容器启动成功"
else
    echo "❌ ComfyUI容器启动失败"
    exit 1
fi

# 等待启动
echo ""
echo "⏳ 等待ComfyUI启动（60秒）..."
sleep 5

# 显示容器状态
echo "📊 容器状态:"
docker-compose -f docker-compose.comfyui-test.yml ps

# 显示日志
echo ""
echo "📋 启动日志:"
docker-compose -f docker-compose.comfyui-test.yml logs --tail 10

# 测试连接
echo ""
echo "🌐 测试连接..."

for i in {1..12}; do
    if curl -s http://localhost:8188 > /dev/null 2>&1; then
        echo "✅ ComfyUI Web界面可访问: http://localhost:8188"
        break
    else
        echo "⏳ 等待ComfyUI启动... ($i/12)"
        sleep 5
    fi
    
    if [ $i -eq 12 ]; then
        echo "❌ ComfyUI Web界面无法访问"
        echo ""
        echo "📋 详细日志:"
        docker-compose -f docker-compose.comfyui-test.yml logs
        exit 1
    fi
done

# 测试API
echo ""
echo "🔌 测试API端点..."
if curl -s http://localhost:8188/system_stats > /dev/null 2>&1; then
    echo "✅ ComfyUI API可访问"
    echo ""
    echo "📊 系统状态:"
    curl -s http://localhost:8188/system_stats | python3 -c "import sys, json; print(json.dumps(json.load(sys.stdin), indent=2))" 2>/dev/null || echo "API响应正常"
else
    echo "⚠️  ComfyUI API暂时无法访问"
fi

# 测试GPU
echo ""
echo "🎮 测试GPU访问..."
if docker exec comfyui_test nvidia-smi > /dev/null 2>&1; then
    echo "✅ GPU可访问"
    docker exec comfyui_test nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv
else
    echo "❌ GPU不可访问"
fi

# 测试目录映射
echo ""
echo "📁 测试目录映射..."
MODEL_COUNT=$(docker exec comfyui_test find /workspace/ComfyUI/models -name "*.safetensors" -o -name "*.ckpt" -o -name "*.bin" | wc -l 2>/dev/null)
echo "✅ 模型文件数量: $MODEL_COUNT"

echo ""
echo "🎉 ComfyUI Docker配置测试完成！"
echo "==============================="
echo ""
echo "🌐 访问地址:"
echo "   ComfyUI Web UI: http://localhost:8188"
echo ""
echo "🔧 管理命令:"
echo "   查看日志: docker-compose -f docker-compose.comfyui-test.yml logs -f"
echo "   停止测试: docker-compose -f docker-compose.comfyui-test.yml down"
echo "   重启测试: docker-compose -f docker-compose.comfyui-test.yml restart"
echo ""
echo "✅ 如果测试成功，可以继续集成到完整服务栈中！" 