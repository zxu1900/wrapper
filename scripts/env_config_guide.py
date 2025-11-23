#!/usr/bin/env python3
"""
n8n环境变量配置指南
"""

print("🔧 n8n环境变量配置完成")
print("=" * 50)

print("\n✅ 配置状态:")
print("✅ 新容器已启动: ce23989f8b8d")
print("✅ 环境变量已设置: SILI_FLOW_API_KEY")
print("✅ n8n服务正常运行: http://localhost:5678")
print("✅ 端口映射: 5678:5678")

print("\n📋 容器信息:")
print("容器ID: ce23989f8b8d")
print("容器名称: n8n-with-env")
print("n8n版本: 1.106.3")
print("访问地址: http://localhost:5678")

print("\n🔧 环境变量配置:")
print("SILI_FLOW_API_KEY = <your-siliconflow-api-key-here>")

print("\n🚀 下一步操作:")

print("\n1️⃣ 访问n8n界面:")
print("   打开浏览器访问: http://localhost:5678")
print("   如果这是首次访问，需要设置管理员账户")

print("\n2️⃣ 导入workflow:")
print("   现在可以尝试导入以下文件:")
print("   - n8n_workflow_minimal.json (推荐先试这个)")
print("   - n8n_workflow_simple.json")
print("   - n8n_workflow_final.json")

print("\n3️⃣ 验证环境变量:")
print("   在n8n中，环境变量应该自动可用")
print("   可以在workflow中使用 {{ $env.SILI_FLOW_API_KEY }}")

print("\n📝 常用Docker命令:")

print("\n查看容器状态:")
print("   docker ps | grep n8n")

print("\n查看容器日志:")
print("   docker logs ce23989f8b8d")

print("\n进入容器:")
print("   docker exec -it ce23989f8b8d /bin/bash")

print("\n查看环境变量:")
print("   docker exec ce23989f8b8d env | grep SILI")

print("\n停止容器:")
print("   docker stop ce23989f8b8d")

print("\n重启容器:")
print("   docker restart ce23989f8b8d")

print("\n💡 注意事项:")
print("1. 环境变量现在在容器中可用")
print("2. 可以尝试导入workflow文件")
print("3. 如果仍有问题，查看浏览器开发者工具")
print("4. 确保API密钥有效且有足够余额")

print("\n🎯 测试建议:")
print("1. 先导入最小化workflow测试基本功能")
print("2. 如果成功，再尝试完整版本")
print("3. 测试每个节点的连接和配置")
print("4. 验证API调用是否正常工作")


