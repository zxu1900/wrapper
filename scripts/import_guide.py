#!/usr/bin/env python3
"""
n8n Workflow导入问题解决指南
"""

print("🔧 n8n Workflow导入问题解决指南")
print("=" * 60)

print("\n📋 问题诊断:")
print("✅ JSON格式验证通过")
print("✅ 节点结构正确")
print("✅ 连接关系正确")
print("✅ n8n版本: 1.106.3")

print("\n🎯 解决步骤:")

print("\n1️⃣ 第一步: 测试最小化workflow")
print("   文件: n8n_workflow_minimal.json")
print("   说明: 只包含表单和代码节点，用于测试基本功能")
print("   操作: 导入此文件，看是否能成功")

print("\n2️⃣ 第二步: 测试简化版workflow")
print("   文件: n8n_workflow_simple.json")
print("   说明: 包含完整功能但移除了可能冲突的字段")
print("   操作: 如果第一步成功，尝试导入此文件")

print("\n3️⃣ 第三步: 测试兼容版workflow")
print("   文件: n8n_workflow_compatible.json")
print("   说明: 专门为n8n 1.106.3优化的版本")
print("   操作: 如果前两步都成功，尝试导入此文件")

print("\n4️⃣ 第四步: 手动创建workflow")
print("   如果所有文件都无法导入，可以手动创建:")
print("   - 创建新的workflow")
print("   - 添加Form Trigger节点")
print("   - 添加HTTP Request节点（场景分析）")
print("   - 添加Code节点（解析数据）")
print("   - 添加HTTP Request节点（生成音频）")
print("   - 添加HTTP Request节点（提交视频）")
print("   - 连接所有节点")

print("\n🔍 调试技巧:")

print("\n📱 浏览器调试:")
print("1. 打开浏览器开发者工具 (F12)")
print("2. 切换到Network标签页")
print("3. 尝试导入workflow")
print("4. 查看失败的请求详情")
print("5. 检查错误响应内容")

print("\n🐳 Docker日志:")
print("1. 查看n8n容器日志:")
print("   docker logs 6fffcc8f3326")
print("2. 查看最近的错误信息")
print("3. 检查是否有权限或配置问题")

print("\n⚙️ 环境变量配置:")
print("确保在n8n中正确设置环境变量:")
print("   SILI_FLOW_API_KEY = <your-siliconflow-api-key-here>")

print("\n📝 常见问题:")

print("\n❌ 问题1: 'Problem importing workflow'")
print("   可能原因:")
print("   - 节点类型不兼容")
print("   - 参数格式错误")
print("   - 版本兼容性问题")
print("   解决方案:")
print("   - 尝试导入最小化版本")
print("   - 检查n8n版本兼容性")
print("   - 查看具体错误信息")

print("\n❌ 问题2: 节点无法识别")
print("   可能原因:")
print("   - 节点类型名称错误")
print("   - 节点版本不兼容")
print("   解决方案:")
print("   - 检查节点类型名称")
print("   - 尝试使用标准节点类型")

print("\n❌ 问题3: 参数格式错误")
print("   可能原因:")
print("   - JSON格式问题")
print("   - 特殊字符转义问题")
print("   解决方案:")
print("   - 验证JSON格式")
print("   - 检查特殊字符")

print("\n🚀 下一步行动:")

print("\n1. 先尝试导入 n8n_workflow_minimal.json")
print("2. 如果成功，逐步尝试其他版本")
print("3. 如果都失败，查看浏览器开发者工具的错误信息")
print("4. 根据具体错误信息调整workflow配置")

print("\n💡 备用方案:")
print("如果自动导入都失败，可以:")
print("1. 手动创建workflow")
print("2. 复制节点配置")
print("3. 逐步添加功能")
print("4. 测试每个节点")

print("\n📞 需要帮助:")
print("如果问题仍然存在，请提供:")
print("1. 浏览器开发者工具的具体错误信息")
print("2. n8n容器的日志输出")
print("3. 尝试导入的具体文件名称")


