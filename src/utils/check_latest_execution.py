#!/usr/bin/env python3
"""
检查最新执行记录的详细信息
"""

import os
import requests
import json
import time

# n8n配置 - 从环境变量读取
N8N_BASE_URL = os.getenv('N8N_BASE_URL', 'http://localhost:5678')
N8N_API_URL = f"{N8N_BASE_URL}/api/v1"
N8N_API_KEY = os.getenv('N8N_API_KEY')
if not N8N_API_KEY:
    raise ValueError("N8N_API_KEY environment variable must be set")

def get_executions():
    """获取所有执行记录"""
    try:
        headers = {"X-N8N-API-KEY": N8N_API_KEY}
        response = requests.get(f"{N8N_API_URL}/executions", headers=headers, timeout=10)
        if response.status_code == 200:
            executions = response.json()
            return executions
        else:
            print(f"❌ 获取执行记录失败: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ 获取执行记录异常: {e}")
        return []

def get_execution_by_id(execution_id):
    """获取特定执行记录"""
    try:
        headers = {"X-N8N-API-KEY": N8N_API_KEY}
        response = requests.get(f"{N8N_API_URL}/executions/{execution_id}", headers=headers, timeout=10)
        if response.status_code == 200:
            execution = response.json()
            return execution
        else:
            print(f"❌ 获取执行记录失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ 获取执行记录异常: {e}")
        return None

def main():
    print("🔍 检查最新执行记录详情")
    print("=" * 50)
    
    # 1. 获取所有执行记录
    executions = get_executions()
    
    if isinstance(executions, dict) and 'data' in executions:
        executions_list = executions['data']
    else:
        executions_list = executions
    
    if not executions_list:
        print("❌ 没有找到执行记录")
        return
    
    # 2. 获取最新的执行记录
    latest_execution = executions_list[0]  # 最新的
    execution_id = latest_execution.get('id')
    
    print(f"🔍 检查执行记录 ID: {execution_id}")
    
    # 3. 获取详细信息
    execution_detail = get_execution_by_id(execution_id)
    if not execution_detail:
        print("❌ 无法获取执行记录详情")
        return
    
    print(f"📋 执行记录详情:")
    print(f"  - ID: {execution_detail.get('id')}")
    print(f"  - Workflow ID: {execution_detail.get('workflowId')}")
    print(f"  - 状态: {execution_detail.get('status')}")
    print(f"  - 开始时间: {execution_detail.get('startedAt')}")
    print(f"  - 结束时间: {execution_detail.get('stoppedAt')}")
    
    # 4. 检查错误信息
    if execution_detail.get('status') == 'error':
        error_info = execution_detail.get('error', {})
        print(f"❌ 错误信息:")
        print(f"  - 消息: {error_info.get('message', '未知错误')}")
        print(f"  - 节点: {error_info.get('node', '未知节点')}")
        print(f"  - 详情: {json.dumps(error_info, indent=2, ensure_ascii=False)}")
    
    # 5. 检查执行数据
    if 'data' in execution_detail:
        print(f"📊 执行数据:")
        for i, node_data in enumerate(execution_detail['data']):
            print(f"  - 节点 {i+1}: {node_data.get('node', '未知')}")
            print(f"    - 状态: {node_data.get('status', '未知')}")
            if 'error' in node_data:
                print(f"    - 错误: {node_data['error'].get('message', '未知错误')}")
            if 'data' in node_data:
                print(f"    - 数据: {json.dumps(node_data['data'], indent=2, ensure_ascii=False)}")
    
    print("=" * 50)
    print("🎉 检查完成!")

if __name__ == "__main__":
    main()


