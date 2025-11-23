#!/usr/bin/env python3
"""
n8n workflow 轮询修复说明
"""

print("🔧 n8n workflow 轮询修复说明")
print("=" * 50)

print("\n📋 问题分析:")
print("❌ 原始workflow假设音频和视频立即生成完成")
print("❌ 缺少视频生成状态的轮询逻辑")
print("❌ '准备融合数据'节点失败，因为视频还未生成完成")
print("✅ 新workflow添加了完整的轮询逻辑")

print("\n🔄 修复逻辑:")

print("\n1️⃣ 新增节点:")
print("   - '准备等待数据': 收集音频和视频请求ID")
print("   - '检查视频状态': 轮询视频生成状态")
print("   - '处理视频状态': 判断是否完成或继续等待")
print("   - '检查是否准备就绪': 条件判断节点")
print("   - '等待重试': 延迟节点")

print("\n2️⃣ 轮询流程:")
print("   音频生成 → 视频提交 → 准备等待数据")
print("   ↓")
print("   检查视频状态 → 处理视频状态")
print("   ↓")
print("   检查是否准备就绪")
print("   ├── 是: 准备融合数据")
print("   └── 否: 等待重试 → 检查视频状态")

print("\n3️⃣ 轮询参数:")
print("   - 最大重试次数: 30次")
print("   - 重试间隔: 10秒")
print("   - 总等待时间: 最多5分钟")

print("\n🔧 技术实现:")

print("\n📊 视频状态检查:")
print("   - API端点: https://api.siliconflow.cn/v1/video/status")
print("   - 请求方法: POST")
print("   - 请求体: {\"request_id\": \"视频请求ID\"}")

print("\n📊 状态判断逻辑:")
print("   - completed/success: 视频生成完成")
print("   - failed/error: 视频生成失败")
print("   - processing: 继续等待")

print("\n📊 条件分支:")
print("   - ready_for_fusion = true: 进入融合流程")
print("   - ready_for_fusion = false: 继续轮询")

print("\n🎯 工作流程:")

print("\n📝 第一阶段: 初始生成")
print("   1. 生成音频 (TTS - 通常同步)")
print("   2. 提交视频生成 (异步)")
print("   3. 准备等待数据")

print("\n📝 第二阶段: 轮询等待")
print("   1. 检查视频状态")
print("   2. 处理状态结果")
print("   3. 条件判断:")
print("      - 完成: 准备融合")
print("      - 失败: 抛出错误")
print("      - 处理中: 等待重试")

print("\n📝 第三阶段: 融合处理")
print("   1. 准备融合数据")
print("   2. 提交融合任务")
print("   3. 检查融合状态")
print("   4. 收集结果")

print("\n💡 关键优势:")

print("\n✅ 可靠性:")
print("   - 确保视频生成完成后再融合")
print("   - 避免因视频未完成导致的融合失败")
print("   - 提供详细的错误信息")

print("\n✅ 灵活性:")
print("   - 可配置的重试次数和间隔")
print("   - 支持不同视频生成时间")
print("   - 自动处理超时情况")

print("\n✅ 监控性:")
print("   - 实时显示轮询进度")
print("   - 提供详细的状态信息")
print("   - 支持调试和问题排查")

print("\n🔍 调试信息:")

print("\n📊 轮询状态显示:")
print("   - 当前重试次数: (1/30)")
print("   - 视频状态: processing/completed/failed")
print("   - 准备状态: ready_for_fusion")

print("\n📊 成功标志:")
print("   - 视频状态: completed")
print("   - ready_for_fusion: true")
print("   - 视频URL: 有效下载链接")

print("\n📊 错误处理:")
print("   - 视频生成失败: 立即停止并报错")
print("   - 轮询超时: 30次重试后停止")
print("   - 网络错误: 重试机制处理")

print("\n🚀 使用建议:")

print("\n📝 参数调整:")
print("   - 根据视频复杂度调整重试次数")
print("   - 根据网络状况调整重试间隔")
print("   - 监控实际生成时间优化参数")

print("\n📝 监控要点:")
print("   - 观察轮询进度")
print("   - 检查视频状态变化")
print("   - 确认融合任务提交")

print("\n📝 故障排除:")
print("   - 如果轮询失败，检查网络连接")
print("   - 如果视频生成失败，检查prompt")
print("   - 如果融合失败，检查本地API服务")

print("\n📁 相关文件:")
print("   - n8n_workflow_with_polling.json (修复版本)")
print("   - n8n_workflow_with_loop_direct_key.json (原始版本)")
print("   - fusion_api_server.py (融合服务)")

print("\n🎉 总结:")
print("   修复版本解决了视频生成轮询问题")
print("   确保音频和视频都准备就绪后再融合")
print("   提供完整的错误处理和状态监控")
print("   支持可配置的轮询参数")


