#!/bin/bash

echo "🔧 修复ComfyUI容器依赖"
echo "====================="

# 检查容器是否运行
if ! docker ps | grep -q comfyui; then
    echo "❌ ComfyUI容器未运行"
    echo "请先启动ComfyUI容器"
    exit 1
fi

echo "📦 在ComfyUI容器中安装OpenGL和图形库依赖..."

# 安装系统级依赖
docker exec comfyui bash -c "
apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libglib2.0-0 \
    libgtk-3-0 \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    libxvidcore-dev \
    libx264-dev \
    libatlas-base-dev \
    gfortran \
    && rm -rf /var/lib/apt/lists/*
"

if [ $? -eq 0 ]; then
    echo "✅ 系统依赖安装成功"
else
    echo "❌ 系统依赖安装失败"
    exit 1
fi

echo ""
echo "📦 安装Python依赖..."

# 安装Python依赖
docker exec comfyui bash -c "
pip install --no-cache-dir \
    opencv-python-headless \
    opencv-contrib-python-headless \
    imageio \
    imageio-ffmpeg \
    moviepy \
    pandas \
    deepdiff
"

if [ $? -eq 0 ]; then
    echo "✅ Python依赖安装成功"
else
    echo "❌ Python依赖安装失败"
    exit 1
fi

echo ""
echo "🔄 重启ComfyUI容器以应用更改..."
docker-compose restart comfyui

echo ""
echo "⏳ 等待ComfyUI重新启动..."
sleep 10

# 测试修复结果
echo ""
echo "🧪 测试修复结果..."

for i in {1..6}; do
    if curl -s http://localhost:8188 > /dev/null 2>&1; then
        echo "✅ ComfyUI重新启动成功"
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
echo "🎉 ComfyUI依赖修复完成！"
echo "======================"
echo "✅ OpenGL库已安装"
echo "✅ OpenCV依赖已修复"  
echo "✅ 其他图形库依赖已安装"
echo ""
echo "🌐 ComfyUI访问地址: http://localhost:8188" 