#!/usr/bin/env python3
"""
测试本地ComfyUI系统完整性
"""

import requests
import json
import time
import sys

import os

# API配置 - 从环境变量读取
LOCAL_API_URL = "http://127.0.0.1:8001"  # 测试脚本运行在宿主机，使用127.0.0.1
N8N_API_URL = "http://localhost:5678/api/v1"
N8N_API_KEY = os.getenv('N8N_API_KEY')
if not N8N_API_KEY:
    raise ValueError("N8N_API_KEY environment variable must be set")

# 测试故事
TEST_STORY = "小马想过河去城里玩，碰到了一条大河，他不知道深浅，在河边很迷茫。这时个性他碰到了一只松鼠，于是他问松鼠水深吗？小松鼠告诉他水可深了，我有一个小伙伴前阵就在这淹死了。这时候来了一只老牛，他对小马说，别听他瞎说，这水才到我脚踝。小马于是更迷茫了，只能跑回去问妈妈 到底小松鼠说的对，还是老牛说的对。小马妈妈语重心长的跟小马说，咱以后不跟傻子玩，村口有桥，过河走桥就行了。"

def test_local_api_status():
    """测试本地API状态"""
    try:
        response = requests.get(f"{LOCAL_API_URL}/api/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 本地API服务正常")
            print(f"   ComfyUI连接: {'正常' if data.get('comfyui_connected') else '异常'}")
            return True
        else:
            print(f"❌ 本地API服务异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 本地API服务连接失败: {e}")
        return False

def test_audio_api():
    """测试音频生成API"""
    try:
        print("\n🎵 测试音频生成API...")
        
        response = requests.post(
            f"{LOCAL_API_URL}/api/audio/speech",
            json={
                "input": "测试音频生成",
                "sync": True
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ 音频生成API正常")
                print(f"   音频文件: {data.get('filename')}")
                return True
            else:
                print(f"❌ 音频生成失败: {data.get('message')}")
                return False
        else:
            print(f"❌ 音频API响应异常: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 音频API测试失败: {e}")
        return False

def test_video_api():
    """测试视频生成API"""
    try:
        print("\n🎬 测试视频生成API...")
        
        response = requests.post(
            f"{LOCAL_API_URL}/api/video/submit",
            json={
                "prompt": "[Little horse] + [A cute little horse by the river, cartoon style]",
                "sync": True
            },
            timeout=300
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ 视频生成API正常")
                print(f"   视频文件: {data.get('video_filename')}")
                print(f"   视频大小: {data.get('video_size')}")
                return True
            else:
                print(f"❌ 视频生成失败: {data.get('message')}")
                return False
        else:
            print(f"❌ 视频API响应异常: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 视频API测试失败: {e}")
        return False

def test_n8n_connection():
    """测试n8n连接"""
    try:
        print("\n🔗 测试n8n连接...")
        
        headers = {
            "Authorization": f"Bearer {N8N_API_KEY}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(f"{N8N_API_URL}/workflows", headers=headers, timeout=10)
        
        if response.status_code == 200:
            workflows = response.json()
            print(f"✅ n8n连接正常")
            print(f"   工作流数量: {len(workflows.get('data', []))}")
            return True
        else:
            print(f"❌ n8n连接异常: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ n8n连接失败: {e}")
        return False

def import_workflow():
    """导入n8n工作流"""
    try:
        print("\n📥 导入n8n工作流...")
        
        # 读取工作流文件
        with open('workflows/n8n_workflow_local_comfyui.json', 'r', encoding='utf-8') as f:
            workflow_data = json.load(f)
        
        headers = {
            "Authorization": f"Bearer {N8N_API_KEY}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            f"{N8N_API_URL}/workflows",
            headers=headers,
            json=workflow_data,
            timeout=30
        )
        
        if response.status_code == 201:
            workflow = response.json()
            workflow_id = workflow.get('data', {}).get('id')
            print(f"✅ 工作流导入成功")
            print(f"   工作流ID: {workflow_id}")
            return workflow_id
        else:
            print(f"❌ 工作流导入失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 工作流导入失败: {e}")
        return None

def main():
    """主测试函数"""
    print("🚀 开始本地ComfyUI系统完整性测试...")
    print("=" * 60)
    
    # 测试本地API状态
    if not test_local_api_status():
        print("\n❌ 本地API服务异常，请先启动:")
        print("   ./start_local_api.sh")
        sys.exit(1)
    
    # 测试音频API
    audio_ok = test_audio_api()
    
    # 测试视频API（可能较慢）
    video_ok = test_video_api()
    
    # 测试n8n连接
    n8n_ok = test_n8n_connection()
    
    # 如果n8n连接正常，尝试导入工作流
    workflow_id = None
    if n8n_ok:
        workflow_id = import_workflow()
    
    print("\n" + "=" * 60)
    print("📊 测试结果总结:")
    print(f"   本地API服务: {'✅ 正常' if True else '❌ 异常'}")
    print(f"   音频生成API: {'✅ 正常' if audio_ok else '❌ 异常'}")
    print(f"   视频生成API: {'✅ 正常' if video_ok else '❌ 异常'}")
    print(f"   n8n连接: {'✅ 正常' if n8n_ok else '❌ 异常'}")
    print(f"   工作流导入: {'✅ 成功' if workflow_id else '❌ 失败'}")
    
    if audio_ok and video_ok and n8n_ok and workflow_id:
        print("\n🎉 系统完整性测试通过！")
        print("\n📋 下一步操作:")
        print("1. 打开n8n界面: http://localhost:5678")
        print("2. 找到导入的工作流: '本地ComfyUI故事转视频工作流'")
        print("3. 激活并测试工作流")
        print("4. 使用预设的小马过河故事进行测试")
    else:
        print("\n❌ 系统测试未完全通过，请检查相关服务")

if __name__ == "__main__":
    main() 