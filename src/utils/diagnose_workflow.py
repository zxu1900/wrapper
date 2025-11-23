#!/usr/bin/env python3
"""
n8n Workflow导入问题诊断脚本
"""

import json
import os

def validate_workflow_file(filename):
    """验证workflow文件的JSON格式"""
    print(f"🔍 验证workflow文件: {filename}")
    print("=" * 50)
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print("✅ JSON格式正确")
    except json.JSONDecodeError as e:
        print(f"❌ JSON格式错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 文件读取错误: {e}")
        return False
    
    # 检查必需字段
    required_fields = ['name', 'nodes', 'connections']
    for field in required_fields:
        if field not in data:
            print(f"❌ 缺少必需字段: {field}")
            return False
        else:
            print(f"✅ 字段存在: {field}")
    
    # 检查节点
    print(f"\n📋 节点信息:")
    print(f"  节点数量: {len(data['nodes'])}")
    
    for i, node in enumerate(data['nodes']):
        print(f"  {i+1}. {node.get('name', 'Unknown')} ({node.get('type', 'Unknown')})")
        
        # 检查节点必需字段
        node_required = ['id', 'name', 'type', 'position']
        for field in node_required:
            if field not in node:
                print(f"    ❌ 节点缺少字段: {field}")
                return False
    
    # 检查连接
    print(f"\n🔗 连接信息:")
    print(f"  连接数量: {len(data['connections'])}")
    
    for source, connections in data['connections'].items():
        print(f"  {source} -> {len(connections['main'][0])} 个目标节点")
    
    print("\n✅ Workflow文件验证通过")
    return True

def create_minimal_workflow():
    """创建最小化的workflow用于测试"""
    minimal_workflow = {
        "name": "Story to Video Test",
        "nodes": [
            {
                "parameters": {
                    "formTitle": "测试表单",
                    "formDescription": "测试输入",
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
                "id": "test-form",
                "name": "测试表单"
            },
            {
                "parameters": {
                    "jsCode": "return [{json: {message: 'Hello from n8n!', input: $('测试表单').first().json.testInput}}];"
                },
                "type": "n8n-nodes-base.code",
                "typeVersion": 2,
                "position": [300, 0],
                "id": "test-code",
                "name": "测试代码"
            }
        ],
        "connections": {
            "测试表单": {
                "main": [
                    [
                        {
                            "node": "测试代码",
                            "type": "main",
                            "index": 0
                        }
                    ]
                ]
            }
        },
        "active": False,
        "settings": {
            "executionOrder": "v1"
        }
    }
    
    with open('n8n_workflow_minimal.json', 'w', encoding='utf-8') as f:
        json.dump(minimal_workflow, f, ensure_ascii=False, indent=2)
    
    print("✅ 创建最小化测试workflow: n8n_workflow_minimal.json")
    return minimal_workflow

def main():
    """主函数"""
    print("🔧 n8n Workflow导入问题诊断")
    print("=" * 60)
    
    # 检查现有文件
    files_to_check = [
        'n8n_workflow.json',
        'n8n_workflow_fixed.json', 
        'n8n_workflow_simple.json'
    ]
    
    for filename in files_to_check:
        if os.path.exists(filename):
            print(f"\n📁 检查文件: {filename}")
            validate_workflow_file(filename)
        else:
            print(f"\n❌ 文件不存在: {filename}")
    
    # 创建最小化测试workflow
    print(f"\n🛠️ 创建最小化测试workflow...")
    create_minimal_workflow()
    
    print(f"\n📝 解决建议:")
    print("1. 先尝试导入 n8n_workflow_minimal.json 测试基本功能")
    print("2. 如果最小化版本可以导入，再尝试 n8n_workflow_simple.json")
    print("3. 检查n8n版本兼容性")
    print("4. 查看n8n控制台错误日志")
    
    print(f"\n🔍 调试步骤:")
    print("1. 打开浏览器开发者工具")
    print("2. 查看Network标签页")
    print("3. 尝试导入workflow")
    print("4. 查看具体的错误响应")

if __name__ == "__main__":
    main()


