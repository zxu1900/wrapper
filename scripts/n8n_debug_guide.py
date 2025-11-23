#!/usr/bin/env python3
"""
n8n错误信息查看指南
"""

print("🔍 n8n错误信息查看指南")
print("=" * 50)

print("\n📱 在n8n界面中查看错误信息:")

print("\n1️⃣ 执行历史:")
print("   - 打开n8n界面: http://localhost:5678")
print("   - 点击左侧菜单的 'Executions'")
print("   - 查看最近的执行记录")
print("   - 点击失败的执行查看详细信息")

print("\n2️⃣ 工作流执行详情:")
print("   - 在Executions页面点击失败的执行")
print("   - 查看每个节点的执行状态")
print("   - 点击失败的节点查看错误信息")
print("   - 查看输入和输出数据")

print("\n3️⃣ 实时日志:")
print("   - 在n8n界面右上角点击设置图标")
print("   - 选择 'Settings'")
print("   - 查看 'Logs' 部分")
print("   - 实时查看系统日志")

print("\n🔧 调试方法:")

print("\n📊 方法1: 检查环境变量")
print("   - 在n8n中点击右上角设置")
print("   - 选择 'Variables'")
print("   - 检查 SILI_FLOW_API_KEY 是否存在")
print("   - 确认值是否正确")

print("\n📊 方法2: 测试单个节点")
print("   - 在workflow中右键点击HTTP Request节点")
print("   - 选择 'Test Step'")
print("   - 查看测试结果和错误信息")

print("\n📊 方法3: 查看节点配置")
print("   - 双击HTTP Request节点")
print("   - 检查URL、Headers、Body配置")
print("   - 确认method参数设置正确")

print("\n🐳 通过Docker查看日志:")

print("\n📋 查看n8n容器日志:")
print("   docker logs ce23989f8b8d --tail 50")

print("\n📋 进入容器查看:")
print("   docker exec -it ce23989f8b8d /bin/bash")
print("   env | grep SILI")

print("\n📋 实时监控日志:")
print("   docker logs ce23989f8b8d -f")

print("\n🔍 常见错误及解决方案:")

print("\n❌ 错误1: 'Authorization failed'")
print("   可能原因:")
print("   - 环境变量未正确传递到n8n")
print("   - API密钥格式错误")
print("   - 账户余额不足")
print("   解决方案:")
print("   - 检查n8n中的环境变量设置")
print("   - 重新设置环境变量")
print("   - 检查账户余额")

print("\n❌ 错误2: 'Invalid token'")
print("   可能原因:")
print("   - API密钥已过期")
print("   - API密钥被撤销")
print("   - 密钥格式不正确")
print("   解决方案:")
print("   - 重新生成API密钥")
print("   - 检查密钥格式")
print("   - 联系SiliconFlow客服")

print("\n❌ 错误3: 'Request timeout'")
print("   可能原因:")
print("   - 网络连接问题")
print("   - API服务响应慢")
print("   - 请求体过大")
print("   解决方案:")
print("   - 增加超时时间")
print("   - 检查网络连接")
print("   - 优化请求数据")

print("\n🎯 调试步骤:")

print("\n1️⃣ 第一步: 检查环境变量")
print("   - 确认API密钥在n8n中可用")
print("   - 检查密钥格式和长度")

print("\n2️⃣ 第二步: 测试单个API调用")
print("   - 使用我们的调试脚本")
print("   - 确认API密钥有效")

print("\n3️⃣ 第三步: 检查n8n配置")
print("   - 查看workflow配置")
print("   - 检查节点参数设置")

print("\n4️⃣ 第四步: 查看详细错误")
print("   - 查看n8n执行日志")
print("   - 分析错误原因")

print("\n💡 实用技巧:")

print("\n🔧 技巧1: 使用测试模式")
print("   - 在n8n中启用测试模式")
print("   - 逐步测试每个节点")
print("   - 查看详细的执行信息")

print("\n🔧 技巧2: 添加调试节点")
print("   - 在关键位置添加Code节点")
print("   - 输出中间数据")
print("   - 验证数据传递")

print("\n🔧 技巧3: 使用浏览器开发者工具")
print("   - 打开浏览器开发者工具")
print("   - 查看Network标签页")
print("   - 监控API请求和响应")

print("\n📞 获取帮助:")

print("\n如果问题仍然存在，请提供:")
print("1. n8n执行日志截图")
print("2. 错误节点的详细配置")
print("3. 环境变量设置截图")
print("4. 浏览器开发者工具的网络请求信息")


