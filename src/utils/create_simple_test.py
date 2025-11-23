#!/usr/bin/env python3
"""
创建简化的测试workflow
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

def create_simple_test_workflow():
    """创建简化的测试workflow"""
    workflow = {
        "name": "Simple Test Workflow",
        "nodes": [
            {
                "parameters": {
                    "formTitle": "简单测试",
                    "formDescription": "测试基本功能",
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
                    "jsCode": "// 简单的数据处理\nconst input = $('测试表单').first().json.testInput;\nconsole.log('🔍 输入数据:', input);\n\nreturn [\n  {\n    json: {\n      message: 'Hello from n8n!',\n      input: input,\n      timestamp: new Date().toISOString()\n    }\n  }\n];"
                },
                "type": "n8n-nodes-base.code",
                "typeVersion": 2,
                "position": [300, 0],
                "id": "process-data",
                "name": "处理数据"
            },
            {
                "parameters": {
                    "jsCode": "// 输出结果\nconst data = $input.first().json;\nconsole.log('🔍 处理结果:', data);\n\nreturn [\n  {\n    json: {\n      ...data,\n      status: 'success',\n      final_message: '测试完成！'\n    }\n  }\n];"
                },
                "type": "n8n-nodes-base.code",
                "typeVersion": 2,
                "position": [500, 0],
                "id": "output-result",
                "name": "输出结果"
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
            },
            "处理数据": {
                "main": [
                    [
                        {
                            "node": "输出结果",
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

def trigger_workflow_webhook(workflow_id, webhook_id, data):
    """通过webhook触发workflow"""
    try:
        url = f"{N8N_BASE_URL}/webhook/{webhook_id}"
        print(f"🔍 触发URL: {url}")
        
        response = requests.post(
            url,
            json=data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        print(f"📊 响应状态: {response.status_code}")
        
        if response.status_code in [200, 201]:
            result = response.json()
            print(f"✅ 触发成功: {result}")
            return result
        else:
            print(f"❌ 触发失败: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 触发workflow异常: {e}")
        return None

def main():
    print("🔍 创建简化测试workflow")
    print("=" * 50)
    
    # 1. 创建简化workflow
    simple_workflow = create_simple_test_workflow()
    workflow = create_workflow(simple_workflow)
    
    if not workflow:
        return
    
    workflow_id = workflow.get('id')
    
    # 2. 激活workflow
    if not activate_workflow(workflow_id):
        return
    
    # 3. 获取webhook ID
    webhook_id = None
    for node in workflow.get('nodes', []):
        if node.get('type') == 'n8n-nodes-base.formTrigger':
            webhook_id = node.get('webhookId')
            break
    
    print(f"🔍 Webhook ID: {webhook_id}")
    
    # 4. 触发workflow
    trigger_data = {
        "testInput": "测试简化workflow"
    }
    
    result = trigger_workflow_webhook(workflow_id, webhook_id, trigger_data)
    if result:
        print("🎉 简化workflow测试成功!")
        print("📋 下一步：检查执行记录")
    else:
        print("❌ 简化workflow测试失败")
    
    print("=" * 50)
    print("🎉 测试完成!")

if __name__ == "__main__":
    main()


