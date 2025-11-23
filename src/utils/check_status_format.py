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

def check_video_status(request_id):
    """检查视频生成状态"""
    
    url = f"{base_url}/v1/video/status"
    data = {"requestId": request_id}
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print(f"完整响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return result
        else:
            print(f"❌ 状态查询失败: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ 状态查询异常: {e}")
        return None

if __name__ == "__main__":
    request_id = "qz9qapb2ma69"
    print(f"检查视频状态: {request_id}")
    check_video_status(request_id)

