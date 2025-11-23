#!/bin/bash

echo "🔄 完全重新安装Docker和GPU支持"
echo "================================="

# 检查是否有sudo权限
if [[ $EUID -ne 0 ]] && ! sudo -n true 2>/dev/null; then
    echo "❌ 需要sudo权限来重新安装Docker"
    exit 1
fi

# 停止现有Docker服务
echo "🛑 停止现有Docker服务..."
sudo systemctl stop docker
sudo systemctl stop docker.socket

# 完全卸载Docker
echo "🗑️  卸载现有Docker..."
sudo apt-get remove -y docker docker-engine docker.io containerd runc docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 清理Docker数据（谨慎）
read -p "是否清理Docker数据目录？这会删除所有容器和镜像！(y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🧹 清理Docker数据..."
    sudo rm -rf /var/lib/docker
    sudo rm -rf /var/lib/containerd
fi

# 更新系统
echo "📦 更新系统包..."
sudo apt-get update

# 安装依赖
echo "📥 安装必要依赖..."
sudo apt-get install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# 添加Docker官方GPG密钥
echo "🔑 添加Docker官方GPG密钥..."
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# 添加Docker仓库
echo "📋 添加Docker仓库..."
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 更新包列表
sudo apt-get update

# 安装最新Docker
echo "🐳 安装最新Docker..."
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 启动Docker
echo "🚀 启动Docker服务..."
sudo systemctl start docker
sudo systemctl enable docker

# 添加用户到docker组
echo "👤 添加当前用户到docker组..."
sudo usermod -aG docker $USER

# 安装NVIDIA Container Toolkit
echo "🎮 安装NVIDIA Container Toolkit..."

# 添加NVIDIA GPG密钥
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

# 添加NVIDIA仓库
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
    sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
    sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

# 更新并安装
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# 配置Docker运行时
echo "⚙️  配置Docker运行时..."
sudo nvidia-ctk runtime configure --runtime=docker

# 创建正确的daemon.json
echo "📝 创建Docker daemon配置..."
sudo tee /etc/docker/daemon.json > /dev/null <<EOF
{
    "registry-mirrors": [
        "https://docker.xuanyuan.me",
        "https://docker.1ms.run",
        "https://docker.m.daocloud.io"
    ],
    "runtimes": {
        "nvidia": {
            "path": "nvidia-container-runtime",
            "runtimeArgs": []
        }
    }
}
EOF

# 重启Docker
echo "🔄 重启Docker服务..."
sudo systemctl restart docker

# 等待Docker启动
echo "⏳ 等待Docker启动..."
sleep 5

# 测试Docker
echo "🧪 测试Docker..."
docker --version

# 测试GPU支持
echo "🎮 测试GPU支持..."
if docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi 2>/dev/null; then
    echo "✅ GPU支持安装成功！"
else
    echo "⚠️  GPU测试失败，可能需要重新登录或重启系统"
fi

echo ""
echo "🎉 Docker和GPU支持重新安装完成！"
echo "================================="
echo "📋 下一步："
echo "1. 重新登录或运行: newgrp docker"
echo "2. 测试: docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi"
echo "3. 如果还是不行，请重启系统" 