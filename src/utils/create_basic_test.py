#!/usr/bin/env python3
"""
创建最基本的测试workflow
"""

import os
import requests
import json

# n8n配置 - 从环境变量读取
N8N_BASE_URL = os.getenv('N8N_BASE_URL', 'http://localhost:5678')
N8N_API_URL = f"{N8N_BASE_URL}/api/v1"
N8N_API_KEY = os.getenv('N8N_API_KEY')
if not N8N_API_KEY:
    raise ValueError("N8N_API_KEY environment variable must be set")

def create_basic_test_workflow():
    """创建最基本的测试workflow"""
    workflow = {
        "name": "Basic Test Workflow",
        "nodes": [
            {
                "parameters": {
                    "formTitle": "基本测试",
                    "formDescription": "测试最基本的n8n功能",
                    "formFields": {
                        "values": [
                            {
                                "fieldLabel": "testInput",
                                "fieldType": "text",
                                "required": True,
                                "placeholder": "输入测试内容..."
                            }
                        ]
                    }
                },
                "type": "n8n-nodes-base.formTrigger",
                "typeVersion": 2.2,
                "position": [0, 0],
                "id": "form-trigger",
                "name": "测试表单"
            },
            {
                "parameters": {
                    "jsCode": "// 最简单的处理\nconst input = $('测试表单').first().json.testInput;\n\nreturn [\n  {\n    json: {\n      message: '测试成功',\n      input: input,\n      timestamp: new Date().toISOString()\n    }\n  }\n];"
                },
                "type": "n8n-nodes-base.code",
                "typeVersion": 2,
                "position": [300, 0],
                "id": "process-data",
                "name": "处理数据"
            }
        ],
        "connections": {
            "测试表单": {
                "main": [
                    [
                        {
                            "node": "处理数据",
                            "type": "main",
                            "index": 0
                        }
                    ]
                ]
            }
        },
        "settings": {
            "executionOrder": "v1"
        }
    }
    return workflow

def create_workflow(workflow_data):
    """创建workflow"""
    try:
        headers = {
            "Content-Type": "application/json",
            "X-N8N-API-KEY": N8N_API_KEY
        }
        response = requests.post(
            f"{N8N_API_URL}/workflows",
            json=workflow_data,
            headers=headers,
            timeout=30
        )
        if response.status_code in [200, 201]:
            workflow = response.json()
            print(f"✅ 创建workflow成功: {workflow.get('id')}")
            return workflow
        else:
            print(f"❌ 创建workflow失败: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ 创建workflow异常: {e}")
        return None

def activate_workflow(workflow_id):
    """激活workflow"""
    try:
        headers = {"X-N8N-API-KEY": N8N_API_KEY}
        response = requests.post(
            f"{N8N_API_URL}/workflows/{workflow_id}/activate",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            print(f"✅ 激活workflow成功: {workflow_id}")
            return True
        else:
            print(f"❌ 激活workflow失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 激活workflow异常: {e}")
        return False

def main():
    print("🔍 创建基本测试workflow")
    print("=" * 50)
    
    # 1. 创建基本workflow
    basic_workflow = create_basic_test_workflow()
    workflow = create_workflow(basic_workflow)
    
    if not workflow:
        return
    
    workflow_id = workflow.get('id')
    
    # 2. 激活workflow
    if not activate_workflow(workflow_id):
        return
    
    print(f"🔍 Workflow ID: {workflow_id}")
    print(f"🔍 请在浏览器中访问: http://localhost:5678")
    print(f"🔍 找到workflow: Basic Test Workflow")
    print(f"🔍 手动触发并观察执行过程")
    
    print("=" * 50)
    print("🎉 基本workflow创建完成!")

if __name__ == "__main__":
    main()


