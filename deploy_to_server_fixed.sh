#!/bin/bash

# 部署脚本 - 将 n8n_learning 服务发布到服务器
# 服务器: root@122.51.173.62

set -e

SERVER="root@122.51.173.62"
REMOTE_DIR="/root/n8n_learning"
LOCAL_DIR="/home/frankyxu/Code/n8n_learning"

echo "🚀 开始部署 n8n_learning 服务到服务器 $SERVER"

# 1. 检查本地 Docker 镜像
echo "📋 检查本地 Docker 镜像..."
docker images | grep n8n_learning

# 2. 保存 Docker 镜像
echo "💾 保存 Docker 镜像..."
docker save n8n_learning-comfyui_api:latest | gzip > comfyui_api.tar.gz
docker save n8n_learning-fusion_api:latest | gzip > fusion_api.tar.gz

# 3. 创建部署包
echo "📦 创建部署包..."
tar -czf n8n_learning_deploy.tar.gz \
    --exclude='*.tar.gz' \
    --exclude='*.log' \
    --exclude='temp/' \
    --exclude='debug/' \
    --exclude='tests/' \
    --exclude='n8n_comfyui_migration_20250916_095158/' \
    --exclude='._*' \
    docker-compose.yml \
    Dockerfile.* \
    *.sh \
    requirements.txt \
    src/ \
    workflows/ \
    docs/ \
    scripts/ \
    api/ \
    comfyui_api.tar.gz \
    fusion_api.tar.gz

echo "📦 部署包创建完成: n8n_learning_deploy.tar.gz"

# 4. 上传到服务器
echo "⬆️  上传文件到服务器..."
scp n8n_learning_deploy.tar.gz $SERVER:/root/

# 5. 在服务器上部署
echo "🔧 在服务器上部署服务..."
ssh $SERVER "bash -s" << 'REMOTE_SCRIPT'
set -e

echo "📁 解压部署包..."
cd /root
tar -xzf n8n_learning_deploy.tar.gz
mkdir -p /root/n8n_learning
mv docker-compose.yml Dockerfile.* *.sh requirements.txt src/ workflows/ docs/ scripts/ api/ comfyui_api.tar.gz fusion_api.tar.gz /root/n8n_learning/ 2>/dev/null || true
cd /root/n8n_learning

echo "🐳 加载 Docker 镜像..."
docker load < comfyui_api.tar.gz
docker load < fusion_api.tar.gz

echo "📋 检查 Docker 镜像..."
docker images | grep n8n_learning

echo "🔧 创建必要的目录..."
mkdir -p output
mkdir -p src/comfyui/workflowv2

echo "🌐 创建 n8n 数据卷..."
docker volume create n8n_data 2>/dev/null || echo "n8n_data 卷已存在"

echo "🚀 启动服务..."
docker-compose down 2>/dev/null || true
docker-compose up -d

echo "⏳ 等待服务启动..."
sleep 10

echo "📊 检查服务状态..."
docker-compose ps

echo "🔍 检查服务日志..."
echo "=== ComfyUI API 日志 ==="
docker-compose logs --tail=20 comfyui_api

echo "=== Fusion API 日志 ==="
docker-compose logs --tail=20 fusion_api

echo "=== N8N 日志 ==="
docker-compose logs --tail=20 n8n

echo "✅ 部署完成！"
echo "🌐 服务访问地址："
echo "   - N8N: http://122.51.173.62:5678"
echo "   - ComfyUI API: http://122.51.173.62:8001"
echo "   - Fusion API: http://122.51.173.62:8002"
REMOTE_SCRIPT

# 6. 清理本地临时文件
echo "🧹 清理临时文件..."
rm -f comfyui_api.tar.gz fusion_api.tar.gz n8n_learning_deploy.tar.gz

echo "✅ 部署完成！"
echo "🌐 服务访问地址："
echo "   - N8N: http://122.51.173.62:5678"
echo "   - ComfyUI API: http://122.51.173.62:8001"
echo "   - Fusion API: http://122.51.173.62:8002"
