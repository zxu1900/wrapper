#!/bin/bash

echo "🧪 测试ComfyUI GPU支持"
echo "====================="

# 测试系统GPU
echo "🖥️  系统GPU状态："
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv

echo ""
echo "🐳 测试Docker GPU支持..."

# 测试基础GPU访问
if docker run --rm --gpus all comfyui:latest python -c "
import torch
print('🔍 PyTorch GPU检测:')
print(f'  CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'  GPU count: {torch.cuda.device_count()}')
    print(f'  GPU name: {torch.cuda.get_device_name(0)}')
    print(f'  CUDA version: {torch.version.cuda}')
    
    # 测试GPU内存
    device = torch.device('cuda:0')
    total_memory = torch.cuda.get_device_properties(device).total_memory / 1024**3
    print(f'  GPU memory: {total_memory:.1f}GB')
else:
    print('  ❌ CUDA不可用')
"; then
    echo "✅ ComfyUI GPU测试成功！"
else
    echo "❌ ComfyUI GPU测试失败"
    echo ""
    echo "🔧 可能的解决方案："
    echo "1. 运行 ./fix_gpu_support.sh"
    echo "2. 重启Docker服务: sudo systemctl restart docker"
    echo "3. 重新构建ComfyUI镜像"
    echo "4. 检查镜像是否包含CUDA支持"
fi

echo ""
echo "📋 如果GPU可用，ComfyUI将能够："
echo "  ✅ 使用GPU加速推理"
echo "  ✅ 加载大型AI模型"
echo "  ✅ 快速生成视频和音频" 