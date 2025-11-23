#!/usr/bin/env python3
"""
n8n Workflow导入脚本
"""

import json
import requests
import os

def import_workflow_to_n8n():
    """导入workflow到n8n"""
    
    print("🚀 导入Story to Video Workflow到n8n")
    print("=" * 60)
    
    # n8n配置
    n8n_url = "http://localhost:5678"
    workflow_file = "n8n_workflow.json"
    
    # 检查workflow文件是否存在
    if not os.path.exists(workflow_file):
        print(f"❌ Workflow文件不存在: {workflow_file}")
        return False
    
    # 读取workflow配置
    try:
        with open(workflow_file, 'r', encoding='utf-8') as f:
            workflow_data = json.load(f)
        print(f"✅ 成功读取workflow配置")
    except Exception as e:
        print(f"❌ 读取workflow文件失败: {e}")
        return False
    
    print(f"\n📋 Workflow信息:")
    print(f"  名称: {workflow_data.get('name', 'Unknown')}")
    print(f"  节点数量: {len(workflow_data.get('nodes', []))}")
    print(f"  ID: {workflow_data.get('id', 'Unknown')}")
    
    print(f"\n🔧 节点列表:")
    for node in workflow_data.get('nodes', []):
        print(f"  - {node.get('name', 'Unknown')} ({node.get('type', 'Unknown')})")
    
    print(f"\n📝 导入说明:")
    print("1. 打开n8n界面: http://localhost:5678/home/workflows")
    print("2. 点击 'Import from file' 或 'Import from URL'")
    print("3. 选择文件: n8n_workflow.json")
    print("4. 配置环境变量: SILI_FLOW_API_KEY")
    print("5. 激活workflow并测试")
    
    print(f"\n⚙️ 环境变量配置:")
    print("在n8n中需要设置以下环境变量:")
    print("  SILI_FLOW_API_KEY = <your-api-key>")
    
    print(f"\n🔗 手动导入步骤:")
    print("1. 复制以下JSON内容:")
    print("=" * 50)
    print(json.dumps(workflow_data, ensure_ascii=False, indent=2))
    print("=" * 50)
    
    return True

def check_n8n_status():
    """检查n8n服务状态"""
    
    print("🔍 检查n8n服务状态...")
    
    try:
        response = requests.get("http://localhost:5678", timeout=10)
        if response.status_code == 200:
            print("✅ n8n服务运行正常")
            return True
        else:
            print(f"❌ n8n服务响应异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 无法连接到n8n服务: {e}")
        return False

if __name__ == "__main__":
    # 检查n8n状态
    if check_n8n_status():
        # 导入workflow
        import_workflow_to_n8n()
    else:
        print("请确保n8n服务正在运行")

