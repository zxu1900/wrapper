#!/bin/bash

# 复制重要文件到新机器的脚本

echo "🎯 准备复制文件到新机器"
echo "================================"

# 创建目标目录
TARGET_DIR="./n8n_project_backup"
mkdir -p "$TARGET_DIR"

# 核心配置文件
echo "📁 复制核心配置文件..."
cp n8n.json "$TARGET_DIR/"
cp prompt.json "$TARGET_DIR/"
cp response.json "$TARGET_DIR/"

# API测试文件
echo "📁 复制API测试文件..."
cp test_siliconflow_api.py "$TARGET_DIR/"
cp test_n8n_api.py "$TARGET_DIR/"
cp test_parallel_workflow.py "$TARGET_DIR/"
cp test_existing_workflow.py "$TARGET_DIR/"

# 调试和监控文件
echo "📁 复制调试文件..."
cp check_execution.py "$TARGET_DIR/"
cp check_latest_execution.py "$TARGET_DIR/"

# 工作流配置文件
echo "📁 复制工作流配置..."
cp n8n_workflow_simple_merge.json "$TARGET_DIR/"
cp n8n_workflow_with_loop_direct_key.json "$TARGET_DIR/"
cp n8n_workflow_2_scenes_debug.json "$TARGET_DIR/"

# 多媒体处理文件
echo "📁 复制多媒体处理文件..."
cp fusion_api_server.py "$TARGET_DIR/"
cp test_video_fusion.py "$TARGET_DIR/"

# 项目文档
echo "📁 复制项目文档..."
cp WORK_SUMMARY.md "$TARGET_DIR/"
cp migrate_to_new_machine.py "$TARGET_DIR/"
cp ESSENTIAL_FILES.txt "$TARGET_DIR/"
cp CONVERSATION_CONTEXT.md "$TARGET_DIR/"
cp CURSOR_CONTEXT_GUIDE.md "$TARGET_DIR/"

# 创建环境变量文件
echo "📁 创建环境变量文件..."
cat > "$TARGET_DIR/env_vars.sh" << 'EOF'
#!/bin/bash
# 环境变量设置脚本

# 请从环境变量读取，不要硬编码
export SILI_FLOW_API_KEY="${SILI_FLOW_API_KEY:-your-siliconflow-api-key-here}"
export DEEPSEEK_API_KEY="${DEEPSEEK_API_KEY:-your-deepseek-api-key-here}"
export N8N_API_KEY="${N8N_API_KEY:-your-n8n-api-key-here}"

echo "✅ 环境变量已设置"
echo "SILI_FLOW_API_KEY: ${SILI_FLOW_API_KEY:0:10}..."
echo "OPENAI_API_KEY: ${OPENAI_API_KEY:0:10}..."
echo "N8N_API_KEY: ${N8N_API_KEY:0:10}..."
EOF

# 创建快速启动脚本
echo "📁 创建快速启动脚本..."
cat > "$TARGET_DIR/quick_start.sh" << 'EOF'
#!/bin/bash

echo "🚀 n8n故事转视频项目 - 快速启动"
echo "================================"

# 设置环境变量
source ./env_vars.sh

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

# 启动n8n
echo "🔧 启动n8n容器..."
docker stop n8n-with-env 2>/dev/null || true
docker rm n8n-with-env 2>/dev/null || true

docker run -d --name n8n-with-env -p 5678:5678 \
  -e SILI_FLOW_API_KEY="$SILI_FLOW_API_KEY" \
  n8nio/n8n

echo "⏳ 等待n8n启动..."
sleep 10

# 测试API
echo "🔍 测试API连接..."
python test_siliconflow_api.py

echo "🎉 启动完成！"
echo "📋 下一步："
echo "1. 打开浏览器访问: http://localhost:5678"
echo "2. 导入工作流: n8n_workflow_simple_merge.json"
echo "3. 激活并测试工作流"
EOF

chmod +x "$TARGET_DIR/quick_start.sh"
chmod +x "$TARGET_DIR/env_vars.sh"

# 创建README文件
echo "📁 创建README文件..."
cat > "$TARGET_DIR/README.md" << 'EOF'
# n8n故事转视频项目

## 快速开始

1. 设置环境变量：
   ```bash
   source env_vars.sh
   ```

2. 启动项目：
   ```bash
   ./quick_start.sh
   ```

3. 打开浏览器访问：http://localhost:5678

4. 导入工作流：n8n_workflow_simple_merge.json

## 重要文件说明

- `test_siliconflow_api.py` - 测试SiliconFlow API
- `test_existing_workflow.py` - 测试n8n工作流
- `check_execution.py` - 检查执行记录
- `WORK_SUMMARY.md` - 项目详细说明

## 故障排除

如果遇到问题，请检查：
1. Docker是否正常运行
2. API密钥是否正确设置
3. 网络连接是否正常
EOF

echo "================================"
echo "🎉 文件复制完成！"
echo ""
echo "📁 备份目录: $TARGET_DIR"
echo ""
echo "📋 在新机器上的操作步骤："
echo "1. 将 $TARGET_DIR 目录复制到新机器"
echo "2. 在新机器上运行: cd $TARGET_DIR"
echo "3. 运行: ./quick_start.sh"
echo "4. 打开浏览器访问: http://localhost:5678"
echo ""
echo "📁 重要文件已包含："
echo "- 所有Python脚本"
echo "- 工作流配置文件"
echo "- API密钥"
echo "- 启动脚本"
echo "- 项目文档"
