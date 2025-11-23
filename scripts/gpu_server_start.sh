#!/bin/bash

# GPU服务器ComfyUI开发 - 快速启动脚本

echo "🎯 GPU服务器ComfyUI开发环境"
echo "================================"

# 服务器信息
echo "📋 服务器信息:"
echo "  - IP: 117.50.205.80"
echo "  - GPU: RTX 3090 (24GB)"
echo "  - 镜像: ComfyUI_v0.3.50"
echo "  - SSH端口: 23"
echo ""

# 连接命令
echo "🚀 快速连接命令:"
echo "ssh -p 23 root@117.50.205.80"
echo "密码: 2Rgz94xs65038aqX"
echo ""

# 检查命令
echo "🔍 环境检查命令:"
echo "# 检查GPU状态"
echo "nvidia-smi"
echo ""
echo "# 检查ComfyUI安装"
echo "ls -la /workspace/comfyui"
echo ""
echo "# 启动ComfyUI"
echo "cd /workspace/comfyui"
echo "python main.py --listen 0.0.0.0 --port 8188"
echo ""

# 开发任务
echo "📋 开发任务清单:"
echo "1. ✅ 连接GPU服务器"
echo "2. 🔧 检查ComfyUI环境"
echo "3. 🎬 开发视频生成工作流"
echo "4. 🎵 开发语音生成工作流"
echo "5. 🔌 创建API接口"
echo "6. 🔗 集成到n8n工作流"
echo ""

# 重要文件
echo "📁 重要文件:"
echo "- GPU_SERVER_CONTEXT.md - 完整开发上下文"
echo "- n8n_workflow_simple_merge.json - 当前n8n工作流"
echo "- test_siliconflow_api.py - API测试脚本"
echo ""

echo "🎉 准备开始GPU服务器开发！"
echo "================================"


