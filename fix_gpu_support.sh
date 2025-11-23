#!/bin/bash

echo "🔧 修复Docker GPU支持"
echo "===================="

# 检查是否为root用户或有sudo权限
if [[ $EUID -ne 0 ]] && ! sudo -n true 2>/dev/null; then
    echo "❌ 需要sudo权限来配置GPU支持"
    exit 1
fi

# 添加NVIDIA Container Toolkit仓库
echo "📦 添加NVIDIA Container Toolkit仓库..."
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
    sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
    sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

# 更新包列表并安装
echo "📥 安装nvidia-container-toolkit..."
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# 配置Docker
echo "⚙️  配置Docker..."
sudo nvidia-ctk runtime configure --runtime=docker --set-as-default

# 修复daemon.json格式
echo "🔧 修复Docker daemon配置..."
sudo tee /etc/docker/daemon.json > /dev/null <<EOF
{
    "default-runtime": "nvidia",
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

# 测试GPU支持
echo "🧪 测试GPU支持..."
if docker run --rm --gpus all nvidia/cuda:11.0-base-ubuntu20.04 nvidia-smi 2>/dev/null; then
    echo "✅ GPU支持配置成功！"
else
    echo "⚠️  GPU测试失败，但配置已完成"
    echo "请检查："
    echo "1. NVIDIA驱动是否正确安装"
    echo "2. 重启系统后再试"
fi

echo ""
echo "🎉 GPU支持修复完成！"
echo "现在可以使用 docker run --gpus all 命令" 