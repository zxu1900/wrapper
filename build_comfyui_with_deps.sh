#!/bin/bash

echo "🔨 构建带依赖的ComfyUI镜像"
echo "========================="

# 检查基础镜像是否存在
if ! docker images | grep -q "comfyui.*latest"; then
    echo "❌ 基础ComfyUI镜像不存在"
    echo "请先构建或获取ComfyUI基础镜像"
    exit 1
fi

echo "✅ 基础ComfyUI镜像存在"

# 停止现有ComfyUI容器
echo ""
echo "🛑 停止现有ComfyUI容器..."
docker-compose stop comfyui 2>/dev/null || true

# 构建新镜像
echo ""
echo "🔨 构建带依赖的ComfyUI镜像..."
docker build -f Dockerfile.comfyui -t comfyui:with-deps .

if [ $? -eq 0 ]; then
    echo "✅ ComfyUI镜像构建成功"
else
    echo "❌ ComfyUI镜像构建失败"
    exit 1
fi

# 更新docker-compose.yml使用新镜像
echo ""
echo "📝 更新docker-compose配置..."
sed -i 's/dockerfile: Dockerfile.comfyui/image: comfyui:with-deps/' docker-compose.yml

# 启动更新后的服务
echo ""
echo "🚀 启动更新后的ComfyUI服务..."
docker-compose up -d comfyui

# 等待启动
echo ""
echo "⏳ 等待ComfyUI启动..."
sleep 15

# 测试启动结果
echo ""
echo "🧪 测试ComfyUI服务..."

for i in {1..6}; do
    if curl -s http://localhost:8188 > /dev/null 2>&1; then
        echo "✅ ComfyUI启动成功"
        break
    else
        echo "⏳ 等待ComfyUI启动... ($i/6)"
        sleep 5
    fi
    
    if [ $i -eq 6 ]; then
        echo "❌ ComfyUI启动超时"
        echo "查看日志："
        docker-compose logs --tail 20 comfyui
        exit 1
    fi
done

echo ""
echo "🎉 ComfyUI镜像更新完成！"
echo "======================="
echo "✅ 新镜像: comfyui:with-deps"
echo "✅ 包含所有必要依赖"
echo "✅ OpenGL/OpenCV支持"
echo ""
echo "🌐 ComfyUI访问地址: http://localhost:8188"
echo ""
echo "📋 镜像信息:"
docker images | grep comfyui 