#!/usr/bin/env python3
"""
调试n8n工作流数据结构
模拟DeepSeek API返回的数据，测试分镜循环的数据流
"""

import json

# 模拟DeepSeek返回的数据结构
deepseek_response = {
    "choices": [
        {
            "message": {
                "content": json.dumps({
                    "total_duration": 40,
                    "scenes": [
                        {
                            "scene_id": 1,
                            "duration": 8,
                            "audio_script": "小马想过河去城里玩，碰到了一条大河，他不知道深浅，在河边很迷茫。",
                            "subtitle": "小马想过河去城里玩，碰到了一条大河，他不知道深浅，在河边很迷茫。",
                            "video_prompt": "[Little horse and wide river] + [A confused little horse stands by a riverbank, looking at the deep water with hesitation, cartoon style, bright colors, children's animation style]"
                        },
                        {
                            "scene_id": 2,
                            "duration": 10,
                            "audio_script": "这时个性他碰到了一只松鼠，于是他问松鼠水深吗？小松鼠告诉他水可深了，我有一个小伙伴前阵就在这淹死了。",
                            "subtitle": "这时个性他碰到了一只松鼠，于是他问松鼠水深吗？小松鼠告诉他水可深了，我有一个小伙伴前阵就在这淹死了。",
                            "video_prompt": "[Little horse and squirrel] + [A small squirrel talking to a confused little horse by the river, warning about deep water, cartoon style, expressive characters]"
                        }
                    ]
                })
            }
        }
    ]
}

def test_data_flow():
    """测试数据流转换"""
    print("🔍 测试n8n数据流转换")
    print("="*50)
    
    # 1. 故事分析节点输出
    print("1️⃣ 故事分析节点输出:")
    story_analysis_output = deepseek_response
    print(json.dumps(story_analysis_output, indent=2, ensure_ascii=False))
    
    # 2. 解析场景数据节点处理
    print("\n2️⃣ 解析场景数据节点处理:")
    content = story_analysis_output["choices"][0]["message"]["content"]
    scenes_data = json.loads(content)
    
    # 模拟添加额外信息
    original_story = "小马过河的故事..."
    scenes = []
    for index, scene in enumerate(scenes_data["scenes"]):
        enhanced_scene = {
            **scene,
            "scene_index": index,
            "original_story": original_story,
            "total_scenes": len(scenes_data["scenes"])
        }
        scenes.append(enhanced_scene)
    
    print(f"解析到 {len(scenes)} 个分镜:")
    for i, scene in enumerate(scenes):
        print(f"分镜 {i+1}:")
        print(f"  - audio_script: {scene['audio_script'][:30]}...")
        print(f"  - video_prompt: {scene['video_prompt'][:30]}...")
        print(f"  - scene_id: {scene['scene_id']}")
    
    # 3. splitInBatches节点处理
    print("\n3️⃣ splitInBatches节点处理:")
    print("每个批次的数据结构:")
    for i, scene in enumerate(scenes):
        print(f"\n批次 {i+1} 数据:")
        print(f"$json.audio_script = '{scene['audio_script']}'")
        print(f"$json.video_prompt = '{scene['video_prompt']}'")
        print(f"$json.scene_id = {scene['scene_id']}")
    
    print("\n4️⃣ HTTP请求应该发送的数据:")
    for i, scene in enumerate(scenes):
        audio_request = {
            "input": scene["audio_script"],
            "sync": True
        }
        video_request = {
            "prompt": scene["video_prompt"],
            "sync": False
        }
        print(f"\n分镜 {i+1}:")
        print(f"音频请求: {json.dumps(audio_request, ensure_ascii=False)}")
        print(f"视频请求: {json.dumps(video_request, ensure_ascii=False)}")

if __name__ == "__main__":
    test_data_flow() 