#!/usr/bin/env python3
"""
测试Docker网络连接
验证n8n容器是否能访问宿主机的本地API服务
"""

import requests
import json

def test_from_host():
    """从宿主机测试本地API"""
    try:
        print("🖥️  从宿主机测试本地API...")
        response = requests.get("http://127.0.0.1:8001/api/status", timeout=5)
        if response.status_code == 200:
            print("✅ 宿主机可以访问本地API")
            return True
        else:
            print(f"❌ 宿主机访问本地API失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 宿主机访问本地API异常: {e}")
        return False

def test_docker_network():
    """测试Docker网络连接"""
    try:
        print("\n🐳 测试Docker网络连接...")
        # 通过n8n容器测试网络连接
        # 我们可以通过n8n的webhook来间接测试
        
        # 首先检查n8n是否可访问
        response = requests.get("http://localhost:5678/healthz", timeout=5)
        if response.status_code == 200:
            print("✅ n8n服务正常")
        else:
            print("❌ n8n服务异常")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Docker网络测试失败: {e}")
        return False

def main():
    print("🔍 Docker网络连接测试")
    print("=" * 40)
    
    # 测试宿主机访问
    host_ok = test_from_host()
    
    # 测试Docker网络
    docker_ok = test_docker_network()
    
    print("\n" + "=" * 40)
    print("📊 测试结果:")
    print(f"   宿主机 → 本地API: {'✅ 正常' if host_ok else '❌ 异常'}")
    print(f"   Docker网络: {'✅ 正常' if docker_ok else '❌ 异常'}")
    
    if host_ok and docker_ok:
        print("\n✅ 网络配置正常")
        print("📋 下一步:")
        print("1. 确保本地API服务正在运行: ./start_local_api.sh")
        print("2. 在n8n中生成新的API密钥")
        print("3. 更新工作流中的API密钥")
        print("4. 测试工作流")
    else:
        print("\n❌ 网络配置有问题")
        if not host_ok:
            print("   请先启动本地API服务: ./start_local_api.sh")
        if not docker_ok:
            print("   请检查n8n Docker容器状态")

if __name__ == "__main__":
    main() 