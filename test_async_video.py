#!/usr/bin/env python3
"""
测试异步视频生成和轮询机制
"""

import requests
import json
import time

LOCAL_API_URL = "http://127.0.0.1:8001"

def test_async_video_generation():
    """测试异步视频生成"""
    print("🎬 测试异步视频生成...")
    
    # 1. 提交视频生成任务（异步）
    video_request = {
        "prompt": "[Little horse] + [A cute little horse by the river, cartoon style]",
        "sync": False  # 异步模式
    }
    
    print("📤 提交视频生成任务...")
    response = requests.post(f"{LOCAL_API_URL}/api/video/submit", json=video_request)
    
    if response.status_code != 200:
        print(f"❌ 视频任务提交失败: {response.status_code}")
        print(response.text)
        return False
    
    result = response.json()
    print(f"✅ 视频任务已提交: {result}")
    
    if result.get('status') != 'processing':
        print(f"❌ 期望状态为 'processing'，实际为: {result.get('status')}")
        return False
    
    request_id = result.get('requestId')
    if not request_id:
        print("❌ 未获取到 requestId")
        return False
    
    print(f"📋 任务ID: {request_id}")
    
    # 2. 轮询检查状态
    print("🔄 开始轮询视频生成状态...")
    max_attempts = 60  # 最多检查10分钟
    attempt = 0
    
    while attempt < max_attempts:
        attempt += 1
        print(f"🔍 第 {attempt} 次检查状态...")
        
        # 检查状态
        status_request = {"requestId": request_id}
        status_response = requests.post(f"{LOCAL_API_URL}/api/video/status", json=status_request)
        
        if status_response.status_code != 200:
            print(f"❌ 状态检查失败: {status_response.status_code}")
            print(status_response.text)
            time.sleep(10)
            continue
        
        status_result = status_response.json()
        print(f"📊 当前状态: {status_result.get('status')}")
        
        if status_result.get('status') == 'success':
            print("✅ 视频生成完成!")
            print(f"📹 视频信息: {status_result}")
            return True
        elif status_result.get('status') == 'error':
            print(f"❌ 视频生成失败: {status_result.get('message')}")
            return False
        elif status_result.get('status') == 'processing':
            print("⏳ 视频仍在生成中，等待10秒后再次检查...")
            time.sleep(10)
        else:
            print(f"⚠️  未知状态: {status_result.get('status')}")
            time.sleep(10)
    
    print("⏰ 轮询超时，视频生成可能需要更长时间")
    return False

def test_sync_vs_async():
    """对比同步和异步模式"""
    print("\n" + "="*50)
    print("🔄 对比同步和异步模式")
    print("="*50)
    
    # 测试异步模式
    print("\n1️⃣ 测试异步模式:")
    start_time = time.time()
    
    async_request = {
        "prompt": "[Test] + [Simple test video]",
        "sync": False
    }
    
    response = requests.post(f"{LOCAL_API_URL}/api/video/submit", json=async_request)
    async_submit_time = time.time() - start_time
    
    print(f"⚡ 异步提交耗时: {async_submit_time:.2f}秒")
    print(f"📋 异步响应: {response.json()}")
    
    # 测试同步模式（注意：这会等待很长时间）
    print("\n2️⃣ 测试同步模式（警告：会等待较长时间）:")
    user_input = input("是否继续测试同步模式？(y/N): ")
    
    if user_input.lower() == 'y':
        start_time = time.time()
        
        sync_request = {
            "prompt": "[Test] + [Simple test video sync]",
            "sync": True
        }
        
        response = requests.post(f"{LOCAL_API_URL}/api/video/submit", json=sync_request, timeout=600)
        sync_total_time = time.time() - start_time
        
        print(f"🐌 同步总耗时: {sync_total_time:.2f}秒")
        print(f"📋 同步响应: {response.json()}")
    else:
        print("⏭️  跳过同步模式测试")

def main():
    print("🧪 异步视频生成测试")
    print("="*50)
    
    # 检查本地API状态
    try:
        response = requests.get(f"{LOCAL_API_URL}/api/status")
        if response.status_code == 200:
            print("✅ 本地API服务正常")
        else:
            print("❌ 本地API服务异常")
            return
    except Exception as e:
        print(f"❌ 无法连接本地API服务: {e}")
        return
    
    # 测试异步视频生成
    success = test_async_video_generation()
    
    if success:
        print("\n🎉 异步视频生成测试成功!")
    else:
        print("\n💥 异步视频生成测试失败!")
    
    # 对比测试
    test_sync_vs_async()

if __name__ == "__main__":
    main() 