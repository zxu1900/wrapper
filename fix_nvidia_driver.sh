#!/bin/bash

echo "🔧 修复NVIDIA驱动版本不匹配问题"
echo "==============================="

# 检查当前状态
echo "📊 当前状态检查："
echo "内核模块版本："
cat /proc/driver/nvidia/version 2>/dev/null | grep "NVRM version" || echo "❌ 无法读取内核模块版本"

echo ""
echo "驱动包版本："
dpkg -l | grep nvidia-driver

echo ""
echo "NVML库版本："
nvidia-smi 2>&1 | head -3 || echo "nvidia-smi失败"

# 方法1：卸载并重新加载内核模块
echo ""
echo "🔄 方法1：重新加载NVIDIA内核模块"
echo "================================="

read -p "是否尝试重新加载NVIDIA内核模块？(y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🛑 卸载NVIDIA内核模块..."
    sudo rmmod nvidia_uvm nvidia_drm nvidia_modeset nvidia 2>/dev/null || echo "某些模块可能正在使用中"
    
    echo "🔄 重新加载NVIDIA内核模块..."
    sudo modprobe nvidia
    sudo modprobe nvidia_modeset
    sudo modprobe nvidia_drm
    sudo modprobe nvidia_uvm
    
    echo "🧪 测试nvidia-smi..."
    nvidia-smi
    
    if [ $? -eq 0 ]; then
        echo "✅ 方法1成功！驱动已修复"
        exit 0
    else
        echo "❌ 方法1失败，继续尝试方法2"
    fi
fi

# 方法2：重新安装驱动
echo ""
echo "🔄 方法2：重新安装NVIDIA驱动"
echo "============================"

read -p "是否重新安装NVIDIA驱动？这可能需要重启系统 (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 更新包列表..."
    sudo apt update
    
    echo "🗑️  完全卸载现有NVIDIA驱动..."
    sudo apt purge -y nvidia-* libnvidia-*
    sudo apt autoremove -y
    
    echo "🧹 清理配置文件..."
    sudo rm -rf /etc/modprobe.d/blacklist-nvidia*.conf
    sudo rm -rf /etc/modprobe.d/nvidia*.conf
    
    echo "📥 重新安装NVIDIA驱动..."
    sudo apt install -y nvidia-driver-570-open
    
    echo "⚙️  重新生成initramfs..."
    sudo update-initramfs -u
    
    echo "🔄 需要重启系统以加载新驱动"
    read -p "是否现在重启系统？(y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🔄 正在重启系统..."
        sudo reboot
    else
        echo "⚠️  请手动重启系统: sudo reboot"
    fi
fi

# 方法3：DKMS重建
echo ""
echo "🔄 方法3：DKMS重建内核模块"
echo "========================"

read -p "是否尝试DKMS重建？(y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 安装DKMS..."
    sudo apt install -y dkms
    
    echo "🔍 查找NVIDIA DKMS模块..."
    dkms status | grep nvidia
    
    echo "🔧 重建NVIDIA内核模块..."
    sudo dkms autoinstall
    
    echo "🧪 测试nvidia-smi..."
    nvidia-smi
    
    if [ $? -eq 0 ]; then
        echo "✅ 方法3成功！驱动已修复"
        exit 0
    else
        echo "❌ 方法3失败"
    fi
fi

echo ""
echo "🚨 所有自动修复方法都已尝试"
echo "=========================="
echo "如果问题仍然存在，建议："
echo "1. 重启系统: sudo reboot"
echo "2. 如果重启后仍有问题，完全重新安装驱动："
echo "   sudo apt purge nvidia-* && sudo apt install nvidia-driver-570-open"
echo "3. 考虑使用不同版本的驱动" 