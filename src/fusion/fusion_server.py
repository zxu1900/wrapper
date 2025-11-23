#!/usr/bin/env python3
"""
本地融合API服务
用于n8n workflow调用，处理音频、视频、字幕的融合
"""

from flask import Flask, request, jsonify, send_file
import requests
import subprocess
import os
import time
import json
import urllib.request
from threading import Thread
import tempfile

app = Flask(__name__)

# 配置
FFMPEG_PATH = "/usr/bin/ffmpeg"
FFPROBE_PATH = "/usr/bin/ffprobe"

class FusionProcessor:
    def __init__(self):
        self.tasks = {}
    
    def download_file(self, url, filename):
        """下载文件"""
        try:
            print(f"正在下载文件: {url} -> {filename}")
            urllib.request.urlretrieve(url, filename)
            print(f"下载完成: {filename}")
            return True
        except Exception as e:
            print(f"下载失败: {e}")
            return False
    
    def create_srt_file(self, subtitle_text, filename):
        """创建SRT字幕文件"""
        try:
            print(f"正在创建字幕文件: {filename}")
            print(f"字幕内容: {subtitle_text}")
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("1\n")
                f.write("00:00:00,000 --> 00:00:10,000\n")
                f.write(f"{subtitle_text}\n\n")
            print(f"字幕文件创建完成: {filename}")
            return True
        except Exception as e:
            print(f"创建字幕文件失败: {e}")
            return False
    
    def merge_audio_video_subtitle(self, video_path, audio_path, subtitle_path, output_path, subtitle_text):
        """融合音频、视频、字幕"""
        try:
            print(f"开始融合文件:")
            print(f"  视频: {video_path}")
            print(f"  音频: {audio_path}")
            print(f"  字幕: {subtitle_path}")
            print(f"  输出: {output_path}")
            print(f"  字幕文本: {subtitle_text}")
            
            # 使用中文字体进行字幕渲染
            # 对字幕文本进行转义，防止特殊字符导致命令失败
            escaped_text = subtitle_text.replace("'", "'\\''").replace(":", "\\:")
            
            cmd = [
                FFMPEG_PATH,
                "-i", video_path,
                "-i", audio_path,
                "-vf", f"drawtext=text='{escaped_text}':fontfile=/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.5:x=(w-text_w)/2:y=h-th-10",
                "-c:v", "libx264",
                "-c:a", "aac",
                "-shortest",
                "-y",
                output_path
            ]
            
            print(f"FFmpeg命令: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            print(f"FFmpeg返回码: {result.returncode}")
            if result.stdout:
                print(f"FFmpeg标准输出: {result.stdout}")
            if result.stderr:
                print(f"FFmpeg错误输出: {result.stderr}")
            
            if result.returncode == 0:
                print("融合成功")
                return True
            else:
                print(f"FFmpeg错误: {result.stderr}")
                return False
        except Exception as e:
            print(f"融合失败: {e}")
            return False
    
    def process_fusion(self, task_id, audio_url, video_url, subtitle, scene_id):
        """处理融合任务"""
        try:
            print(f"开始处理任务 {task_id}，使用video_url: {video_url}")
            print(f"字幕内容: {subtitle}")
            
            # 1. 下载音频文件
            audio_filename = f"/tmp/audio_{task_id}.mp3"
            if not self.download_file(audio_url, audio_filename):
                self.tasks[task_id] = {"status": "failed", "message": "音频下载失败"}
                return
            
            # 2. 下载视频文件
            video_filename = f"/tmp/video_{task_id}.mp4"
            if not self.download_file(video_url, video_filename):
                self.tasks[task_id] = {"status": "failed", "message": "视频下载失败"}
                return
            
            # 3. 创建字幕文件（虽然不使用，但保留用于调试）
            subtitle_filename = f"/tmp/subtitle_{task_id}.srt"
            if not self.create_srt_file(subtitle, subtitle_filename):
                self.tasks[task_id] = {"status": "failed", "message": "字幕文件创建失败"}
                return
            
            # 4. 融合文件（直接使用字幕文本）
            output_filename = f"/tmp/fused_{task_id}.mp4"
            if not self.merge_audio_video_subtitle(video_filename, audio_filename, subtitle_filename, output_filename, subtitle):
                self.tasks[task_id] = {"status": "failed", "message": "文件融合失败"}
                return
            
            # 5. 清理临时文件
            for temp_file in [audio_filename, video_filename, subtitle_filename]:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            
            # 6. 更新任务状态
            self.tasks[task_id] = {
                "status": "completed",
                "result_file": output_filename,
                "message": "融合完成"
            }
            
            print(f"任务 {task_id} 处理完成")
            
        except Exception as e:
            print(f"任务 {task_id} 处理异常: {e}")
            import traceback
            print(f"错误堆栈: {traceback.format_exc()}")
            self.tasks[task_id] = {"status": "failed", "message": f"处理失败: {str(e)}"}

# 全局处理器
fusion_processor = FusionProcessor()

@app.route('/api/fusion', methods=['POST'])
def fusion_endpoint():
    """融合API接口"""
    try:
        data = request.json
        audio_url = data.get('audio_url')
        video_url = data.get('video_url')
        subtitle = data.get('subtitle')
        scene_id = data.get('scene_id')
        
        print(f"收到融合请求: {data}")
        
        # 检查必要参数
        if not all([audio_url, video_url, subtitle, scene_id]):
            return jsonify({"error": "缺少必要参数: audio_url, video_url, subtitle, scene_id"}), 400
        
        # 生成任务ID
        task_id = f"{scene_id}_{int(time.time())}"
        
        # 启动异步处理
        thread = Thread(target=fusion_processor.process_fusion, 
                       args=(task_id, audio_url, video_url, subtitle, scene_id))
        thread.start()
        
        return jsonify({
            "task_id": task_id,
            "status": "processing",
            "message": "任务已启动"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/fusion/status/<task_id>', methods=['GET'])
def fusion_status(task_id):
    """查询融合任务状态"""
    if task_id not in fusion_processor.tasks:
        return jsonify({"error": "任务不存在"}), 404
    
    task_info = fusion_processor.tasks[task_id]
    return jsonify(task_info)

@app.route('/api/fusion/download/<task_id>', methods=['GET'])
def fusion_download(task_id):
    """下载融合结果"""
    if task_id not in fusion_processor.tasks:
        return jsonify({"error": "任务不存在"}), 404
    
    task_info = fusion_processor.tasks[task_id]
    if task_info["status"] != "completed":
        return jsonify({"error": "任务未完成"}), 400
    
    result_file = task_info["result_file"]
    if not os.path.exists(result_file):
        return jsonify({"error": "结果文件不存在"}), 404
    
    return send_file(result_file, as_attachment=True, download_name=f"fused_video_{task_id}.mp4")

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({"status": "healthy", "timestamp": time.time()})

if __name__ == '__main__':
    print("🚀 启动融合API服务...")
    print("📡 服务地址: http://localhost:8002")
    print("🔧 API接口:")
    print("  POST /api/fusion - 提交融合任务")
    print("  GET /api/fusion/status/<task_id> - 查询任务状态")
    print("  GET /api/fusion/download/<task_id> - 下载结果")
    print("  GET /health - 健康检查")
    
    app.run(host='0.0.0.0', port=8002, debug=True)
