#!/bin/bash

# N8N Story-to-Video Project 测试脚本

echo "🧪 运行 N8N Story-to-Video Project 测试"
echo "======================================"

cd tests

echo "🎵 测试音频生成..."
python3 test_audio_only.py

echo ""
echo "🎬 测试ComfyUI API..."
python3 test_comfyui_api.py

echo ""
echo "🔗 测试N8N API..."
python3 test_n8n_api.py

echo ""
echo "🎯 测试完整系统..."
python3 test_complete_system.py

echo ""
echo "✅ 测试完成!"
