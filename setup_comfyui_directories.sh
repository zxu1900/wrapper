#!/bin/bash

echo "🗂️  设置ComfyUI目录结构"
echo "======================="

COMFYUI_BASE="/home/frankyxu/Code/ComfyUI"

echo "📁 检查ComfyUI基础目录..."
if [ ! -d "$COMFYUI_BASE" ]; then
    echo "❌ ComfyUI基础目录不存在: $COMFYUI_BASE"
    echo "请确认ComfyUI已正确安装到该路径"
    exit 1
else
    echo "✅ ComfyUI基础目录存在: $COMFYUI_BASE"
fi

echo ""
echo "📂 检查和创建必要的子目录..."

DIRECTORIES=(
    "models"
    "output" 
    "input"
    "user"
    "custom_nodes"
)

for dir in "${DIRECTORIES[@]}"; do
    full_path="$COMFYUI_BASE/$dir"
    if [ ! -d "$full_path" ]; then
        echo "⚠️  创建目录: $full_path"
        mkdir -p "$full_path"
        chmod 755 "$full_path"
    else
        echo "✅ 目录存在: $full_path"
    fi
done

echo ""
echo "🔍 检查模型文件..."
MODEL_DIRS=(
    "models/checkpoints"
    "models/vae"
    "models/loras"
    "models/embeddings"
    "models/controlnet"
    "models/clip_vision"
    "models/diffusers"
    "models/unet"
)

for model_dir in "${MODEL_DIRS[@]}"; do
    full_path="$COMFYUI_BASE/$model_dir"
    if [ ! -d "$full_path" ]; then
        echo "⚠️  创建模型目录: $full_path"
        mkdir -p "$full_path"
        chmod 755 "$full_path"
    else
        echo "✅ 模型目录存在: $full_path"
        # 显示目录中的文件数量
        file_count=$(find "$full_path" -type f | wc -l)
        echo "   📊 包含 $file_count 个文件"
    fi
done

echo ""
echo "🔐 设置目录权限..."
# 确保Docker可以访问这些目录
sudo chown -R $USER:$USER "$COMFYUI_BASE"
chmod -R 755 "$COMFYUI_BASE"

echo ""
echo "📊 目录结构总览:"
echo "================"
tree "$COMFYUI_BASE" -L 3 -d 2>/dev/null || find "$COMFYUI_BASE" -type d -name ".*" -prune -o -type d -print | head -20

echo ""
echo "💾 磁盘使用情况:"
echo "================"
du -sh "$COMFYUI_BASE"/* 2>/dev/null | sort -hr

echo ""
echo "✅ ComfyUI目录设置完成！"
echo "======================="
echo "📋 映射配置:"
echo "   宿主机: $COMFYUI_BASE"
echo "   容器内: /workspace/ComfyUI"
echo "   端口: 8188 (Web UI)" 