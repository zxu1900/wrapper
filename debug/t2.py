# 收集所有分镜的处理结果
import json
from datetime import datetime

# 获取所有输入结果
all_results = [item['json'] for item in items]

if not all_results:
    raise Exception('没有接收到分镜处理结果')

print(f"收到 {len(all_results)} 个分镜结果")

# 获取基本信息
first_result = all_results[0]
original_story = first_result.get('original_story', '未知故事')
total_scenes = first_result.get('total_scenes', len(all_results))

# 按scene_id排序
sorted_results = sorted(all_results, key=lambda x: x.get('scene_id', 0))

# 统计成功率
fusion_success_count = sum(1 for r in sorted_results if r.get('status') == 'success')
audio_success_count = sum(1 for r in sorted_results if r.get('audio_data'))
video_success_count = sum(1 for r in sorted_results if r.get('video_url'))

print(f"融合成功: {fusion_success_count}/{total_scenes}")
print(f"音频成功: {audio_success_count}/{total_scenes}")
print(f"视频成功: {video_success_count}/{total_scenes}")

# 准备场景结果数据
scene_results = []
for result in sorted_results:
    scene_result = {
        'scene_id': result.get('scene_id'),
        'scene_index': result.get('scene_index'),
        'duration': result.get('duration'),
        'audio_script': result.get('audio_script'),
        'subtitle': result.get('subtitle'),
        'video_prompt': result.get('video_prompt'),
        
        # 结果状态
        'fusion_success': result.get('status') == 'success',
        'has_audio_data': bool(result.get('audio_data')),
        'has_video_url': bool(result.get('video_url')),
        
        # 文件信息
        'fusion_result': result.get('result', {}),
        'video_url': result.get('video_url'),
        'fusion_url': result.get('result', {}).get('fusion_url', '') if result.get('result') else ''
    }
    scene_results.append(scene_result)

# 创建最终汇总
summary = {
    # 基本信息
    'original_story': original_story,
    'total_scenes': total_scenes,
    'processed_scenes': len(sorted_results),
    
    # 成功率统计
    'fusion_success_count': fusion_success_count,
    'audio_success_count': audio_success_count,
    'video_success_count': video_success_count,
    'fusion_success_rate': f"{fusion_success_count}/{total_scenes}",
    'audio_success_rate': f"{audio_success_count}/{total_scenes}",
    'video_success_rate': f"{video_success_count}/{total_scenes}",
    
    # 整体状态
    'all_fusion_successful': fusion_success_count == total_scenes,
    'all_audio_successful': audio_success_count == total_scenes,
    'all_video_successful': video_success_count == total_scenes,
    'all_scenes_successful': fusion_success_count == total_scenes,
    
    # 场景详细结果
    'scene_results': scene_results,
    
    # 元数据
    'timestamp': datetime.now().isoformat(),
    'processing_start': first_result.get('timestamp'),
}

print(f"所有分镜处理完成:")
print(f"  总计: {summary['total_scenes']} 个分镜")
print(f"  融合成功率: {summary['fusion_success_rate']}")
print(f"  音频成功率: {summary['audio_success_rate']}")
print(f"  视频成功率: {summary['video_success_rate']}")
print(f"  全部成功: {summary['all_scenes_successful']}")

return [{'json': summary}]