#!/bin/bash

echo "📦 打包n8n ComfyUI项目工作文件"
echo "============================="

# 创建打包目录
PACK_DIR="n8n_comfyui_migration_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$PACK_DIR"

echo "📁 复制核心文件..."

# 复制Docker配置
cp docker-compose*.yml "$PACK_DIR/"
cp Dockerfile.* "$PACK_DIR/"

# 复制脚本
cp *.sh "$PACK_DIR/"
chmod +x "$PACK_DIR"/*.sh

# 复制源代码
cp -r src "$PACK_DIR/"

# 复制工作流
cp -r workflows "$PACK_DIR/"

# 复制测试文件
cp test_*.py "$PACK_DIR/"
cp requirements.txt "$PACK_DIR/"

# 复制文档
cp -r docs "$PACK_DIR/"

# 复制配置文件
cp README.md "$PACK_DIR/" 2>/dev/null || echo "README.md not found"

# 创建恢复脚本
cat > "$PACK_DIR/restore_work.sh" << 'EOF'
#!/bin/bash

echo "🚀 恢复n8n ComfyUI项目工作环境"
echo "==============================="

# 检查系统
echo "🔍 检查系统环境..."
if ! command -v nvidia-smi &> /dev/null; then
    echo "❌ 未检测到NVIDIA GPU或驱动"
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装"
    exit 1
fi

echo "✅ 系统检查通过"

# 设置权限
echo "⚙️  设置脚本权限..."
chmod +x *.sh

# 检查NVIDIA驱动
echo "🎮 检查NVIDIA驱动..."
if ! nvidia-smi > /dev/null 2>&1; then
    echo "⚠️  NVIDIA驱动有问题，运行修复脚本..."
    ./fix_nvidia_driver.sh
else
    echo "✅ NVIDIA驱动正常"
fi

# 检查Docker GPU支持
echo "🐳 检查Docker GPU支持..."
if ! docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi > /dev/null 2>&1; then
    echo "⚠️  Docker GPU支持有问题，运行修复脚本..."
    ./fix_gpu_support.sh
else
    echo "✅ Docker GPU支持正常"
fi

echo ""
echo "🎉 工作环境恢复完成！"
echo "====================="
echo "📋 下一步："
echo "1. 阅读文档: docs/WORK_MIGRATION_PACKAGE.md"
echo "2. 启动服务: ./start_all_services.sh"
echo "3. 导入工作流: workflows/n8n_workflow_simple_loop.json"

EOF

chmod +x "$PACK_DIR/restore_work.sh"

# 创建项目信息文件
cat > "$PACK_DIR/PROJECT_INFO.md" << 'EOF'
# n8n ComfyUI 故事转视频项目

## 快速开始
1. 运行恢复脚本: `./restore_work.sh`
2. 阅读详细文档: `docs/WORK_MIGRATION_PACKAGE.md`

## 核心问题
- NVIDIA驱动版本不匹配需要修复
- 使用 `./fix_nvidia_driver.sh` 修复

## 主要成果
- ✅ 解决了n8n变量传递问题
- ✅ 创建了简化循环工作流
- ✅ 完成了Docker服务栈配置

EOF

# 备份n8n数据（如果存在）
if docker volume ls | grep -q n8n_data; then
    echo "💾 备份n8n数据..."
    docker run --rm -v n8n_data:/data -v "$(pwd)/$PACK_DIR":/backup alpine tar czf /backup/n8n_backup.tar.gz /data 2>/dev/null || echo "n8n数据备份失败（可能容器未运行）"
fi

# 创建压缩包
echo "🗜️  创建压缩包..."
tar czf "${PACK_DIR}.tar.gz" "$PACK_DIR"

echo ""
echo "✅ 打包完成！"
echo "============="
echo "📦 打包文件: ${PACK_DIR}.tar.gz"
echo "📁 解压目录: $PACK_DIR"
echo ""
echo "🚀 在新机器上使用："
echo "1. 解压: tar xzf ${PACK_DIR}.tar.gz"
echo "2. 进入: cd $PACK_DIR"
echo "3. 恢复: ./restore_work.sh"
echo ""
echo "📋 包含文件："
ls -la "$PACK_DIR" 