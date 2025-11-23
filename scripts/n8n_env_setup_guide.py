#!/usr/bin/env python3
"""
n8n环境变量设置指南
"""

print("🔧 n8n环境变量设置指南")
print("=" * 50)

print("\n📋 问题诊断:")
print("✅ API密钥本身有效（本地测试通过）")
print("✅ Docker容器环境变量正确设置")
print("❌ n8n中环境变量引用可能有问题")

print("\n🔧 解决方案:")

print("\n1️⃣ 方法1: 在n8n界面中设置环境变量")
print("   步骤:")
print("   1. 打开n8n界面: http://localhost:5678")
print("   2. 点击右上角设置图标")
print("   3. 选择 'Variables'")
print("   4. 点击 'Add Variable'")
print("   5. 名称: SILI_FLOW_API_KEY")
print("   6. 值: <your-siliconflow-api-key-here>")
print("   7. 保存")

print("\n2️⃣ 方法2: 使用修复版本的workflow")
print("   文件: n8n_workflow_test_api_fixed.json")
print("   特点:")
print("   - 使用Code节点处理环境变量")
print("   - 避免直接在HTTP Request中引用环境变量")
print("   - 提供详细的调试信息")

print("\n3️⃣ 方法3: 重启n8n容器")
print("   命令:")
print("   docker restart ce23989f8b8d")
print("   原因: 确保环境变量正确加载")

print("\n🎯 推荐步骤:")

print("\n📝 第一步: 在n8n中设置环境变量")
print("   这是最直接的解决方案")
print("   确保n8n能正确读取到API密钥")

print("\n📝 第二步: 测试修复版本workflow")
print("   导入 n8n_workflow_test_api_fixed.json")
print("   查看环境变量检查节点的输出")
print("   确认API密钥是否正确读取")

print("\n📝 第三步: 如果仍然失败")
print("   检查n8n的Variables设置")
print("   确认变量名称和值正确")
print("   尝试重启n8n容器")

print("\n🔍 调试信息:")

print("\n📊 环境变量检查节点输出:")
print("   应该显示:")
print("   - api_key_exists: true")
print("   - api_key_length: 51")
print("   - api_key_preview: <your-api-key-preview>...")

print("\n📊 如果显示未设置:")
print("   1. 检查n8n Variables设置")
print("   2. 确认变量名称大小写正确")
print("   3. 重启n8n容器")

print("\n💡 关键要点:")

print("\n✅ n8n环境变量设置:")
print("   - 变量名: SILI_FLOW_API_KEY")
print("   - 变量值: <your-siliconflow-api-key-here>")
print("   - 类型: String")

print("\n✅ 在workflow中引用:")
print("   - 使用 {{ $env.SILI_FLOW_API_KEY }}")
print("   - 或在Code节点中使用 $env.SILI_FLOW_API_KEY")

print("\n✅ 验证方法:")
print("   - 查看环境变量检查节点的输出")
print("   - 确认api_key_exists为true")
print("   - 确认api_key_length为51")

print("\n🚀 下一步行动:")

print("\n1. 在n8n界面中设置环境变量")
print("2. 导入修复版本的测试workflow")
print("3. 运行测试并查看结果")
print("4. 如果成功，再导入完整的workflow")

print("\n📁 可用文件:")
print("   - n8n_workflow_test_api_fixed.json (推荐)")
print("   - n8n_workflow_fixed_apis.json (完整版本)")


