# 准备等待音频和视频生成完成的数据
import json
from datetime import datetime

# 获取合并后的输入数据
all_inputs = items
print(f"收到 {len(all_inputs)} 个输入")

# 分离不同类型的数据
audio_response = None
video_response = None
scene_data = None

for item in all_inputs:
    data = item['json']
    print(f"数据类型检查: {list(data.keys())[:5]}...")
    
    # 根据数据特征识别类型
    if 'audio_data' in data or ('status' in data and 'filename' in data):
        audio_response = data
        print("识别为音频响应")
    elif 'request_id' in data:
        video_response = data
        print("识别为视频响应")
    elif 'scene_id' in data and 'audio_script' in data:
        scene_data = data
        print("识别为场景数据")

print(f"音频响应: {audio_response.get('status') if audio_response else 'None'}")
print(f"视频请求ID: {video_response.get('request_id') if video_response else 'None'}")
print(f"场景ID: {scene_data.get('scene_id') if scene_data else 'None'}")

# 获取必要数据
audio_data = audio_response if audio_response else {}
video_request_id = video_response.get('request_id') if video_response else ''
subtitle = scene_data.get('subtitle', '') if scene_data else ''
scene_id = scene_data.get('scene_id', 0) if scene_data else 0

# 准备等待数据
wait_data = {
    'audio_data': audio_data,
    'video_request_id': video_request_id,
    'subtitle': subtitle,
    'scene_id': scene_id,
    'scene_index': scene_data.get('scene_index', 0) if scene_data else 0,
    'total_scenes': scene_data.get('total_scenes', 1) if scene_data else 1,
    'original_story': scene_data.get('original_story', '') if scene_data else '',
    'duration': scene_data.get('duration', 0) if scene_data else 0,
    'audio_script': scene_data.get('audio_script', '') if scene_data else '',
    'video_prompt': scene_data.get('video_prompt', '') if scene_data else '',
    
    # 状态控制
    'audio_ready': True,  # TTS通常是同步的
    'video_ready': False,  # 视频需要轮询
    'ready_for_fusion': False,
    'max_retries': 40,  # 最大重试次数 (400秒 / 10秒间隔)
    'current_retry': 0,
    'retry_interval': 10000,  # 重试间隔10秒
    'timestamp': datetime.now().isoformat()
}

print(f"准备等待场景 {scene_id} 的视频生成完成")

return [{'json': wait_data}]