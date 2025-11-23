#!/usr/bin/env python3
"""
检查workflow详细信息
"""

import requests
import json

import os

# n8n配置 - 从环境变量读取
N8N_BASE_URL = os.getenv('N8N_BASE_URL', 'http://localhost:5678')
N8N_API_URL = f"{N8N_BASE_URL}/api/v1"
N8N_API_KEY = os.getenv('N8N_API_KEY')
if not N8N_API_KEY:
    raise ValueError("N8N_API_KEY environment variable must be set")

def get_workflows():
    """获取所有workflow"""
    try:
        headers = {"X-N8N-API-KEY": N8N_API_KEY}
        response = requests.get(f"{N8N_API_URL}/workflows", headers=headers, timeout=10)
        if response.status_code == 200:
            workflows = response.json()
            return workflows
        else:
            print(f"❌ 获取workflow失败: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ 获取workflow异常: {e}")
        return []

def get_workflow_by_id(workflow_id):
    """获取特定workflow"""
    try:
        headers = {"X-N8N-API-KEY": N8N_API_KEY}
        response = requests.get(f"{N8N_API_URL}/workflows/{workflow_id}", headers=headers, timeout=10)
        if response.status_code == 200:
            workflow = response.json()
            return workflow
        else:
            print(f"❌ 获取workflow失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ 获取workflow异常: {e}")
        return None

def main():
    print("🔍 检查workflow详细信息")
    print("=" * 50)
    
    # 1. 获取所有workflow
    workflows = get_workflows()
    
    if isinstance(workflows, dict) and 'data' in workflows:
        workflows_list = workflows['data']
    else:
        workflows_list = workflows
    
    print(f"🔍 找到 {len(workflows_list)} 个workflow")
    
    # 2. 找到最新的workflow
    if workflows_list:
        latest_workflow = workflows_list[-1]  # 最新的
        workflow_id = latest_workflow.get('id')
        
        print(f"🔍 检查最新workflow: {workflow_id}")
        
        # 3. 获取详细信息
        workflow_detail = get_workflow_by_id(workflow_id)
        if workflow_detail:
            print(f"📋 Workflow详情:")
            print(f"  - 名称: {workflow_detail.get('name')}")
            print(f"  - 状态: {'激活' if workflow_detail.get('active') else '未激活'}")
            print(f"  - 节点数量: {len(workflow_detail.get('nodes', []))}")
            
            # 4. 检查Form Trigger节点
            for node in workflow_detail.get('nodes', []):
                if node.get('type') == 'n8n-nodes-base.formTrigger':
                    print(f"  - Form Trigger节点:")
                    print(f"    - ID: {node.get('id')}")
                    print(f"    - Webhook ID: {node.get('webhookId')}")
                    print(f"    - 参数: {json.dumps(node.get('parameters', {}), indent=2, ensure_ascii=False)}")
        else:
            print("❌ 无法获取workflow详情")
    else:
        print("❌ 没有找到workflow")
    
    print("=" * 50)
    print("🎉 检查完成!")

if __name__ == "__main__":
    main()


