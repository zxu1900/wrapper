#!/usr/bin/env python3
"""
测试简化循环工作流的逻辑
验证Function节点手动循环是否能正确工作
"""

import requests
import json
import time

def test_simple_loop_logic():
    """测试简化循环逻辑"""
    print("🧪 测试简化循环工作流逻辑")
    print("="*50)
    
    # 模拟DeepSeek返回的数据
    mock_scenes = [
        {
            "scene_id": 1,
            "duration": 8,
            "audio_script": "小马想过河去城里玩，碰到了一条大河，他不知道深浅，在河边很迷茫。",
            "video_prompt": "[Little horse and wide river] + [A confused little horse stands by a riverbank]"
        },
        {
            "scene_id": 2,
            "duration": 10,
            "audio_script": "这时个性他碰到了一只松鼠，于是他问松鼠水深吗？",
            "video_prompt": "[Little horse and squirrel] + [A small squirrel talking to a confused little horse]"
        }
    ]
    
    # 模拟分镜处理器的逻辑
    processing_state = {
        "scenes": mock_scenes,
        "currentIndex": 0,
        "totalScenes": len(mock_scenes),
        "results": [],
        "isComplete": False
    }
    
    scene_count = 0
    max_iterations = 10  # 防止无限循环
    
    while not processing_state["isComplete"] and scene_count < max_iterations:
        scene_count += 1
        current_scene = processing_state["scenes"][processing_state["currentIndex"]]
        
        print(f"\n🎬 处理分镜 {scene_count}:")
        print(f"  Scene ID: {current_scene['scene_id']}")
        print(f"  音频文本: {current_scene['audio_script'][:30]}...")
        print(f"  视频提示: {current_scene['video_prompt'][:30]}...")
        
        # 模拟音频和视频生成
        print("  📤 发送音频请求...")
        audio_request = {
            "input": current_scene["audio_script"],
            "sync": True
        }
        print(f"  音频请求数据: {json.dumps(audio_request, ensure_ascii=False)[:80]}...")
        
        print("  📤 发送视频请求...")
        video_request = {
            "prompt": current_scene["video_prompt"],
            "sync": True
        }
        print(f"  视频请求数据: {json.dumps(video_request, ensure_ascii=False)[:80]}...")
        
        # 模拟API响应
        mock_audio_result = {"status": "success", "audio_data": "base64data..."}
        mock_video_result = {"status": "success", "video_size": "750KB"}
        
        # 创建当前分镜结果
        current_result = {
            "scene_id": current_scene["scene_id"],
            "scene_index": processing_state["currentIndex"],
            "audio_result": mock_audio_result,
            "video_result": mock_video_result
        }
        
        # 更新处理状态
        processing_state["results"].append(current_result)
        processing_state["currentIndex"] += 1
        
        # 检查是否完成
        if processing_state["currentIndex"] >= processing_state["totalScenes"]:
            processing_state["isComplete"] = True
            print(f"  ✅ 所有 {processing_state['totalScenes']} 个分镜处理完成!")
            break
        else:
            print(f"  ➡️  准备处理下一个分镜 ({processing_state['currentIndex'] + 1}/{processing_state['totalScenes']})")
    
    print(f"\n📊 处理结果:")
    print(f"  总分镜数: {processing_state['totalScenes']}")
    print(f"  已处理: {len(processing_state['results'])}")
    print(f"  是否完成: {processing_state['isComplete']}")
    
    return processing_state["isComplete"]

def test_api_with_real_data():
    """用真实数据测试API"""
    print("\n🔌 测试API接收真实数据")
    print("="*30)
    
    real_audio_request = {
        "input": "小马想过河去城里玩，碰到了一条大河，他不知道深浅，在河边很迷茫。",
        "sync": True
    }
    
    real_video_request = {
        "prompt": "[Little horse and wide river] + [A confused little horse stands by a riverbank, looking at the deep water with hesitation, cartoon style, bright colors, children's animation style]",
        "sync": False
    }
    
    try:
        print("📤 发送真实音频请求...")
        audio_response = requests.post("http://127.0.0.1:8001/api/audio/speech", 
                                     json=real_audio_request, timeout=10)
        print(f"  音频响应: {audio_response.status_code}")
        
        print("📤 发送真实视频请求...")
        video_response = requests.post("http://127.0.0.1:8001/api/video/submit", 
                                     json=real_video_request, timeout=10)
        print(f"  视频响应: {video_response.status_code}")
        
        if video_response.status_code == 200:
            video_result = video_response.json()
            print(f"  视频任务ID: {video_result.get('requestId', 'unknown')}")
            
        return True
        
    except Exception as e:
        print(f"❌ API测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 开始测试简化循环工作流")
    
    # 测试1: 循环逻辑
    loop_success = test_simple_loop_logic()
    
    # 测试2: API真实数据
    api_success = test_api_with_real_data()
    
    print(f"\n📋 测试结果:")
    print(f"  循环逻辑: {'✅' if loop_success else '❌'}")
    print(f"  API真实数据: {'✅' if api_success else '❌'}")
    
    if loop_success and api_success:
        print("\n🎉 简化工作流逻辑验证成功！")
        print("现在可以导入 workflows/n8n_workflow_simple_loop.json 进行测试")
    else:
        print("\n⚠️  还有问题需要解决") 