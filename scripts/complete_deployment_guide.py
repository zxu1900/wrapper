#!/usr/bin/env python3
"""
完整的故事转视频系统部署指南
"""

print("🎬 完整的故事转视频系统部署指南")
print("=" * 60)

print("\n📋 系统架构:")
print("1. n8n Workflow (自动化编排)")
print("2. 本地融合API服务 (音频+视频+字幕融合)")
print("3. SiliconFlow API (AI服务)")
print("4. FFmpeg (视频处理)")

print("\n🔧 部署步骤:")

print("\n1️⃣ 启动融合API服务:")
print("   命令: python fusion_api_server.py")
print("   端口: 5000")
print("   功能: 处理音频、视频、字幕的融合")

print("\n2️⃣ 导入n8n workflow:")
print("   文件: n8n_workflow_with_fusion.json")
print("   包含: 完整的融合流程")
print("   节点: 6个核心节点")

print("\n3️⃣ 配置环境变量:")
print("   n8n容器: SILI_FLOW_API_KEY")
print("   本地API: 已内置API密钥")

print("\n4️⃣ 测试完整流程:")
print("   输入故事 → 生成分镜 → 并行生成音频和视频")
print("   → 提交融合任务 → 等待完成 → 获取结果")

print("\n📡 API接口说明:")

print("\n🔗 融合API接口:")
print("POST /api/fusion")
print("请求体:")
print("  {")
print("    \"audio_url\": \"音频文件URL\",")
print("    \"video_request_id\": \"视频请求ID\",")
print("    \"subtitle\": \"字幕内容\",")
print("    \"scene_id\": \"场景ID\"")
print("  }")

print("\n📊 响应:")
print("  {")
print("    \"task_id\": \"任务ID\",")
print("    \"status\": \"processing\",")
print("    \"message\": \"任务已启动\"")
print("  }")

print("\n🔍 状态查询:")
print("GET /api/fusion/status/<task_id>")
print("响应:")
print("  {")
print("    \"status\": \"processing|completed|failed\",")
print("    \"result_file\": \"结果文件路径\",")
print("    \"message\": \"处理信息\"")
print("  }")

print("\n📥 下载结果:")
print("GET /api/fusion/download/<task_id>")
print("功能: 下载融合后的视频文件")

print("\n🎯 完整workflow流程:")

print("\n📝 节点1: 故事输入表单")
print("   功能: 用户输入故事内容")
print("   输出: storyInput")

print("\n🧠 节点2: 场景分析")
print("   功能: 调用DeepSeek生成分镜数据")
print("   输入: storyInput")
print("   输出: 结构化JSON")

print("\n🔍 节点3: 解析场景数据")
print("   功能: 解析JSON并生成任务")
print("   输出: scene_id, audio_script, subtitle, video_prompt")

print("\n🎵 节点4: 生成音频")
print("   功能: 调用SiliconFlow TTS")
print("   输入: audio_script")
print("   输出: 音频文件URL")

print("\n🎬 节点5: 提交视频生成")
print("   功能: 调用SiliconFlow视频生成")
print("   输入: video_prompt")
print("   输出: 视频请求ID")

print("\n🔗 节点6: 提交融合任务")
print("   功能: 调用本地融合API")
print("   输入: 音频URL + 视频ID + 字幕")
print("   输出: 融合任务ID")

print("\n⏳ 节点7: 检查融合状态")
print("   功能: 轮询融合任务状态")
print("   输出: 最终视频文件")

print("\n💡 技术特点:")

print("\n✅ 完全自动化:")
print("   - 无需手动下载文件")
print("   - 自动处理异步任务")
print("   - 自动清理临时文件")

print("\n✅ 错误处理:")
print("   - 网络错误重试")
print("   - 超时处理")
print("   - 详细错误信息")

print("\n✅ 可扩展性:")
print("   - 支持多场景处理")
print("   - 支持批量处理")
print("   - 支持自定义参数")

print("\n🚀 启动命令:")

print("\n1. 启动融合API服务:")
print("   python fusion_api_server.py")

print("\n2. 访问n8n界面:")
print("   http://localhost:5678")

print("\n3. 导入workflow:")
print("   n8n_workflow_with_fusion.json")

print("\n4. 配置环境变量:")
print("   SILI_FLOW_API_KEY")

print("\n5. 激活workflow并测试")

print("\n📊 监控和调试:")

print("\n🔍 API服务日志:")
print("   - 查看融合处理进度")
print("   - 监控错误信息")
print("   - 检查文件下载状态")

print("\n📱 n8n执行日志:")
print("   - 查看节点执行状态")
print("   - 监控API调用结果")
print("   - 检查数据传递")

print("\n🎯 测试建议:")

print("\n1. 先测试单个场景:")
print("   - 使用简单故事")
print("   - 验证基本流程")
print("   - 检查输出质量")

print("\n2. 再测试多场景:")
print("   - 使用复杂故事")
print("   - 验证并行处理")
print("   - 检查性能表现")

print("\n3. 最后优化配置:")
print("   - 调整超时时间")
print("   - 优化错误处理")
print("   - 改进用户体验")

print("\n🎉 系统优势:")

print("\n🌟 技术优势:")
print("   - 全栈AI集成")
print("   - 自动化程度高")
print("   - 处理速度快")

print("\n🌟 用户体验:")
print("   - 操作简单")
print("   - 结果质量高")
print("   - 处理透明")

print("\n🌟 扩展性:")
print("   - 支持多种格式")
print("   - 可定制化强")
print("   - 易于维护")


