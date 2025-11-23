#!/usr/bin/env python3
import json
import os
import requests

# SiliconFlow API配置
api_key = os.getenv('SILI_FLOW_API_KEY')
base_url = "https://api.siliconflow.cn"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

def get_available_models():
    """获取SiliconFlow平台可用的模型列表"""
    
    print("🔍 获取SiliconFlow平台可用模型列表...")
    print("=" * 60)
    
    # 尝试获取模型列表
    try:
        response = requests.get(
            f"{base_url}/v1/models", 
            headers=headers, 
            timeout=30
        )
        
        if response.status_code == 200:
            models = response.json()
            print("✅ 成功获取模型列表")
            print(json.dumps(models, ensure_ascii=False, indent=2))
            
            # 保存模型列表
            with open('siliconflow_models.json', 'w', encoding='utf-8') as f:
                json.dump(models, f, ensure_ascii=False, indent=2)
            
            return models
        else:
            print(f"❌ 获取模型列表失败 (状态码: {response.status_code})")
            print(f"错误信息: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 获取模型列表异常: {e}")
        return None

def test_basic_chat():
    """测试基本的聊天功能"""
    
    print("\n📋 测试基本聊天功能...")
    
    # 尝试一些常见的模型名称
    common_models = [
        "qwen2.5-7b-instruct",
        "qwen2.5-7b",
        "qwen2.5",
        "deepseek-chat",
        "deepseek-coder",
        "glm-4-9b-chat"
    ]
    
    for model in common_models:
        print(f"\n尝试模型: {model}")
        
        try:
            data = {
                "model": model,
                "messages": [
                    {"role": "user", "content": "你好"}
                ],
                "max_tokens": 50
            }
            
            response = requests.post(
                f"{base_url}/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"✅ 模型 {model} 可用!")
                result = response.json()
                print(f"响应: {result['choices'][0]['message']['content']}")
                return model
            else:
                print(f"❌ 模型 {model} 不可用 (状态码: {response.status_code})")
                
        except Exception as e:
            print(f"❌ 测试模型 {model} 失败: {e}")
    
    return None

if __name__ == "__main__":
    # 首先尝试获取模型列表
    models = get_available_models()
    
    # 如果获取模型列表失败，尝试基本聊天测试
    if not models:
        print("\n尝试基本聊天测试...")
        working_model = test_basic_chat()
        if working_model:
            print(f"\n🎉 找到可用模型: {working_model}")
        else:
            print("\n❌ 未找到可用模型")

