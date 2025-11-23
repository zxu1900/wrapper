#!/usr/bin/env python3
"""
n8n循环处理多个分镜的说明
"""

print("🔄 n8n循环处理多个分镜的说明")
print("=" * 50)

print("\n📋 问题分析:")
print("❌ 原始workflow只能处理一个分镜")
print("✅ 新workflow支持循环处理多个分镜")

print("\n🔄 循环处理逻辑:")

print("\n1️⃣ 关键节点: '分镜循环处理' (Split In Batches)")
print("   功能:")
print("   - 接收解析后的场景数组")
print("   - 将数组拆分成单个场景")
print("   - 为每个场景创建独立的执行流程")
print("   - 配置: mode='combine', combineBy='combineAll'")

print("\n2️⃣ 数据流:")
print("   故事输入 → 场景分析 → 解析场景数据 → 分镜循环处理")
print("   ↓")
print("   每个分镜并行处理:")
print("   ├── 生成音频")
print("   ├── 提交视频生成")
print("   ├── 准备融合数据")
print("   ├── 提交融合任务")
print("   ├── 检查融合状态")
print("   └── 收集分镜结果")
print("   ↓")
print("   合并所有分镜")

print("\n3️⃣ 并行处理优势:")
print("   ✅ 多个分镜同时处理，提高效率")
print("   ✅ 每个分镜独立处理，互不影响")
print("   ✅ 支持不同分镜的不同处理时间")
print("   ✅ 自动收集所有分镜的结果")

print("\n🔧 技术实现:")

print("\n📊 Split In Batches节点配置:")
print("   - 类型: n8n-nodes-base.splitInBatches")
print("   - 模式: combine")
print("   - 组合方式: combineAll")
print("   - 输入: 场景数组")
print("   - 输出: 单个场景对象")

print("\n📊 数据传递:")
print("   每个循环迭代包含:")
print("   - scene_id: 场景ID")
print("   - duration: 时长")
print("   - audio_script: 音频脚本")
print("   - subtitle: 字幕")
print("   - video_prompt: 视频提示")
print("   - task_index: 任务索引")
print("   - total_scenes: 总场景数")

print("\n📊 结果收集:")
print("   - 所有分镜处理完成后")
print("   - 按scene_id排序")
print("   - 收集所有视频文件路径")
print("   - 生成最终合并视频")

print("\n🎯 工作流程:")

print("\n📝 第一阶段: 场景分析")
print("   1. 输入故事内容")
print("   2. 调用DeepSeek分析场景")
print("   3. 解析JSON返回的场景数据")

print("\n📝 第二阶段: 分镜循环")
print("   1. Split In Batches拆分场景")
print("   2. 每个分镜并行处理:")
print("      - 生成音频 (TTS)")
print("      - 生成视频 (Text-to-Video)")
print("      - 融合音频+视频+字幕")
print("   3. 收集每个分镜的结果")

print("\n📝 第三阶段: 最终合并")
print("   1. 收集所有分镜的处理结果")
print("   2. 按顺序合并所有视频")
print("   3. 输出完整的视频文件")

print("\n💡 关键优势:")

print("\n✅ 自动化处理:")
print("   - 无需手动处理每个分镜")
print("   - 自动并行处理提高效率")
print("   - 自动收集和合并结果")

print("\n✅ 错误处理:")
print("   - 单个分镜失败不影响其他分镜")
print("   - 可以重试失败的分镜")
print("   - 提供详细的错误信息")

print("\n✅ 可扩展性:")
print("   - 支持任意数量的分镜")
print("   - 可以根据需要调整处理逻辑")
print("   - 支持不同的视频生成参数")

print("\n🔍 调试信息:")

print("\n📊 循环处理状态:")
print("   每个分镜会显示:")
print("   - 当前处理的分镜ID")
print("   - 总进度 (如: 2/5)")
print("   - 处理状态 (成功/失败)")

print("\n📊 结果验证:")
print("   最终输出包含:")
print("   - total_scenes: 总场景数")
print("   - scene_results: 每个场景的结果")
print("   - video_files: 所有视频文件路径")
print("   - merged_video_path: 合并后的视频路径")

print("\n🚀 使用建议:")

print("\n📝 测试阶段:")
print("   1. 先用少量分镜测试 (1-2个)")
print("   2. 确认每个步骤正常工作")
print("   3. 检查生成的音频和视频质量")

print("\n📝 生产阶段:")
print("   1. 根据故事复杂度调整分镜数量")
print("   2. 监控处理时间和资源使用")
print("   3. 定期检查生成的视频质量")

print("\n📝 优化建议:")
print("   1. 根据API限制调整并行数量")
print("   2. 优化视频生成参数")
print("   3. 添加更多的错误处理逻辑")

print("\n📁 相关文件:")
print("   - n8n_workflow_with_loop.json (推荐)")
print("   - n8n_workflow_fixed_apis.json (原始版本)")
print("   - fusion_api_server.py (融合服务)")

print("\n🎉 总结:")
print("   新的循环处理workflow解决了多分镜处理的问题")
print("   支持并行处理，提高效率")
print("   自动收集和合并结果")
print("   提供完整的端到端解决方案")


