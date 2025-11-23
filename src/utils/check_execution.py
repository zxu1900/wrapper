#!/usr/bin/env python3
"""
检查workflow执行状态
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
    print("🔍 检查workflow执行状态")
    print("=" * 50)
    
    # 1. 获取所有执行记录
    executions = get_executions()
    
    if isinstance(executions, dict) and 'data' in executions:
        executions_list = executions['data']
    else:
        executions_list = executions
    
    print(f"🔍 找到 {len(executions_list)} 个执行记录")
    
    # 2. 显示最近的执行记录
    if executions_list:
        # 按时间排序，显示最新的
        sorted_executions = sorted(executions_list, key=lambda x: x.get('startedAt', ''), reverse=True)
        
        for i, execution in enumerate(sorted_executions[:5]):  # 显示最近5个
            print(f"\n📋 执行记录 {i+1}:")
            print(f"  - ID: {execution.get('id')}")
            print(f"  - Workflow ID: {execution.get('workflowId')}")
            print(f"  - 状态: {execution.get('status')}")
            print(f"  - 开始时间: {execution.get('startedAt')}")
            print(f"  - 结束时间: {execution.get('stoppedAt')}")
            
            # 如果有错误，显示错误信息
            if execution.get('status') == 'error':
                print(f"  - 错误: {execution.get('error', {}).get('message', '未知错误')}")
            
            # 如果有数据，显示数据
            if 'data' in execution:
                print(f"  - 数据节点数: {len(execution['data'])}")
                for j, node_data in enumerate(execution['data']):
                    print(f"    - 节点 {j+1}: {node_data.get('node', '未知')}")
    
    print("=" * 50)
    print("🎉 检查完成!")

if __name__ == "__main__":
    main()


