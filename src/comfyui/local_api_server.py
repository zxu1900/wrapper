#!/usr/bin/env python3
"""
本地ComfyUI API包装器
提供与SiliconFlow API兼容的接口，用于n8n工作流集成
"""

from flask import Flask, request, jsonify
import requests
import json
import uuid
import time
import base64
import os
from datetime import datetime
import logging
import sys

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# 添加控制台处理器
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

app = Flask(__name__)

# ComfyUI配置
COMFYUI_URL = os.getenv("COMFYUI_URL", "http://comfyui:8188")
FUSION_OUTPUT_DIR = "/app/output"
COMFYUI_OUTPUT_DIR = "/app/comfyui_output"

def get_file_url(filename):
    """生成文件访问URL"""
    return f"{COMFYUI_URL}/view?filename={filename}"

# 音频工作流模板 - 使用Index TTS
AUDIO_WORKFLOW = {
    "1": {
        "inputs": {
            "audio_file": "input/test_audio.mp3",
            "seek_seconds": 0,
            "duration": 0
        },
        "class_type": "VHS_LoadAudio",
        "_meta": {
            "title": "Load Audio"
        }
    },
    "2": {
        "inputs": {
            "filename_prefix": "n8naudio",  # 不使用子目录
            "quality": "V0",
            "audioUI": "",
            "audio": ["3", 0]
        },
        "class_type": "SaveAudioMP3",
        "_meta": {
            "title": "Save Audio (MP3)"
        }
    },
    "3": {
        "inputs": {
            "text": "",  # 动态设置
            "model_version": "Index-TTS",
            "language": "auto",  # 自动检测语言
            "speed": 1.0,
            "seed": 42,  # 固定种子以获得一致结果
            "temperature": 0.7,  # 降低温度以获得更稳定的输出
            "top_p": 0.9,
            "top_k": 50,
            "repetition_penalty": 1.1,  # 降低重复惩罚
            "length_penalty": 1.0,
            "num_beams": 1,  # 使用贪婪搜索
            "max_mel_tokens": 500,  # 稍微减少以避免过长
            "sentence_split": "auto",  # 自动句子分割
            "speak_and_recognation": {
                "__value__": [False, True]
            },
            "reference_audio": ["1", 0]
        },
        "class_type": "IndexTTSNode",
        "_meta": {
            "title": "Index TTS"
        }
    }
}

# 视频工作流模板 - 使用GGUF量化模型
VIDEO_WORKFLOW = {
    "3": {
        "inputs": {
            "seed": -1,  # 动态设置随机种子
            "steps": 20,
            "cfg": 5,
            "sampler_name": "uni_pc",
            "scheduler": "simple",
            "denoise": 1,
            "model": ["48", 0],
            "positive": ["6", 0],
            "negative": ["7", 0],
            "latent_image": ["55", 0]
        },
        "class_type": "KSampler",
        "_meta": {
            "title": "K采样器"
        }
    },
    "6": {
        "inputs": {
            "text": "",  # 动态设置
            "speak_and_recognation": {
                "__value__": [False, True]
            },
            "clip": ["38", 0]
        },
        "class_type": "CLIPTextEncode",
        "_meta": {
            "title": "CLIP Text Encode (Positive Prompt)"
        }
    },
    "7": {
        "inputs": {
            "text": "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走",
            "speak_and_recognation": {
                "__value__": [False, True]
            },
            "clip": ["38", 0]
        },
        "class_type": "CLIPTextEncode",
        "_meta": {
            "title": "CLIP Text Encode (Negative Prompt)"
        }
    },
    "8": {
        "inputs": {
            "samples": ["3", 0],
            "vae": ["39", 0]
        },
        "class_type": "VAEDecode",
        "_meta": {
            "title": "VAE解码"
        }
    },
    "38": {
        "inputs": {
            "clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
            "type": "wan",
            "device": "default"
        },
        "class_type": "CLIPLoader",
        "_meta": {
            "title": "加载CLIP"
        }
    },
    "39": {
        "inputs": {
            "vae_name": "wan2.2_vae.safetensors"
        },
        "class_type": "VAELoader",
        "_meta": {
            "title": "加载VAE"
        }
    },
    "48": {
        "inputs": {
            "shift": 8,
            "model": ["60", 0]
        },
        "class_type": "ModelSamplingSD3",
        "_meta": {
            "title": "采样算法（SD3）"
        }
    },
    "55": {
        "inputs": {
            "width": 1280,
            "height": 704,
            "length": 24,  # 将在submit_video中根据duration动态设置为 duration*24+1
            "batch_size": 1,
            "vae": ["39", 0]
        },
        "class_type": "Wan22ImageToVideoLatent",
        "_meta": {
            "title": "Wan22ImageToVideoLatent"
        }
    },
    "57": {
        "inputs": {
            "fps": 24,
            "images": ["8", 0]
        },
        "class_type": "CreateVideo",
        "_meta": {
            "title": "创建视频"
        }
    },
    "58": {
        "inputs": {
            "filename_prefix": "n8nvideo",  # 不使用子目录，与video_story.json一致
            "format": "auto",
            "codec": "auto",
            "video": ["57", 0]
        },
        "class_type": "SaveVideo",
        "_meta": {
            "title": "保存视频"
        }
    },
    "60": {
        "inputs": {
            "unet_name": "Wan2.2-TI2V-5B-Q5_K_M.gguf"  # 使用GGUF量化模型
        },
        "class_type": "UnetLoaderGGUF",  # 使用GGUF加载器
        "_meta": {
            "title": "Unet Loader (GGUF)"
        }
    }
}

def submit_workflow(workflow_data):
    """提交工作流到ComfyUI"""
    client_id = str(uuid.uuid4())
    
    try:
        response = requests.post(
            f"{COMFYUI_URL}/prompt",
            json={
                "prompt": workflow_data,
                "client_id": client_id
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            prompt_id = result.get("prompt_id")
            return prompt_id, client_id
        else:
            logger.error(f"工作流提交失败: {response.status_code} - {response.text}")
            return None, None
            
    except Exception as e:
        logger.error(f"工作流提交异常: {e}")
        return None, None

def wait_for_completion(prompt_id, timeout=300):
    """等待工作流完成"""
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            # 检查队列状态
            response = requests.get(f"{COMFYUI_URL}/queue")
            if response.status_code == 200:
                queue_data = response.json()
                
                # 检查是否还在队列中
                running = queue_data.get('queue_running', [])
                pending = queue_data.get('queue_pending', [])
                
                # 检查当前prompt_id是否还在队列中
                in_queue = any(item[1] == prompt_id for item in running + pending)
                
                if not in_queue:
                    # 任务已完成
                    return True
                    
            time.sleep(2)
            
        except Exception as e:
            logger.error(f"检查队列状态失败: {e}")
            time.sleep(2)
    
    return False

def find_latest_output_file(prefix, extensions):
    """查找最新的输出文件"""
    try:
        files = []
        for ext in extensions:
            pattern_files = [f for f in os.listdir(COMFYUI_OUTPUT_DIR) 
                           if f.startswith(prefix) and f.endswith(ext)]
            files.extend([(f, os.path.getmtime(os.path.join(COMFYUI_OUTPUT_DIR, f))) 
                         for f in pattern_files])
        
        if not files:
            return None
            
        # 按修改时间排序，返回最新的
        latest_file = max(files, key=lambda x: x[1])[0]
        return os.path.join(COMFYUI_OUTPUT_DIR, latest_file)
        
    except Exception as e:
        logger.error(f"查找输出文件失败: {e}")
        return None

@app.route('/api/audio/speech', methods=['POST'])
def generate_audio():
    """音频生成API - 使用ComfyUI的Index TTS"""
    try:
        data = request.get_json()
        text_input = data.get('input', '')
        sync = data.get('sync', False)
        
        logger.info(f"收到音频生成请求: {text_input[:50]}...")
        
        # 准备音频工作流
        workflow = AUDIO_WORKFLOW.copy()
        workflow["3"]["inputs"]["text"] = text_input
        workflow["3"]["inputs"]["seed"] = int(time.time())  # 使用时间戳作为种子
        
        # 提交工作流
        prompt_id, client_id = submit_workflow(workflow)
        
        if not prompt_id:
            return jsonify({
                "status": "error",
                "message": "音频工作流提交失败"
            }), 500
        
        if sync:
            # 同步模式 - 等待完成
            logger.info(f"等待音频生成完成: {prompt_id}")
            
            if wait_for_completion(prompt_id, timeout=300):
                # 查找生成的音频文件
                audio_file = find_latest_output_file("n8naudio", [".mp3"])
                
                if audio_file:
                    with open(audio_file, 'rb') as f:
                        audio_data = base64.b64encode(f.read()).decode('utf-8')
                    
                    file_size = os.path.getsize(audio_file)
                    filename = os.path.basename(audio_file)
                    
                    return jsonify({
                        "status": "success",
                        "message": "音频生成完成",
                        "audio_data": audio_data,
                        "filename": filename,
                        "audio_url": get_file_url(filename),
                        "audio_size": f"{file_size} bytes",
                        "request_id": prompt_id
                    })
                else:
                    return jsonify({
                        "status": "error",
                        "message": "未找到生成的音频文件",
                        "request_id": prompt_id
                    }), 500
            else:
                return jsonify({
                    "status": "error",
                    "message": "音频生成超时",
                    "request_id": prompt_id
                }), 500
        else:
            # 异步模式
            return jsonify({
                "prompt_id": prompt_id,
                "status": "processing",
                "message": "音频生成任务已提交"
            })
            
    except Exception as e:
        logger.error(f"音频生成失败: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/video/submit', methods=['POST'])
def submit_video():
    """视频生成提交API"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')
        sync = data.get('sync', False)
        duration = data.get('duration', 25)  # 默认6秒
        
        logger.info(f"收到视频生成请求: {prompt[:50]}...")
        
        # 准备视频工作流
        workflow = VIDEO_WORKFLOW.copy()
        workflow["6"]["inputs"]["text"] = prompt
        workflow["3"]["inputs"]["seed"] = int(time.time())  # 使用时间戳作为种子
        
        # 根据duration设置视频长度
        workflow["55"]["inputs"]["length"] = duration * 24 + 1  # 每秒24帧，加1帧作为缓冲
        
        # 提交工作流
        prompt_id, client_id = submit_workflow(workflow)
        
        if not prompt_id:
            return jsonify({
                "status": "error",
                "message": "工作流提交失败"
            }), 500
        
        if sync:
            # 同步模式 - 等待完成
            logger.info(f"等待视频生成完成: {prompt_id}")
            
            if wait_for_completion(prompt_id, timeout=600):
                # 查找生成的视频文件
                video_file = find_latest_output_file("n8nvideo", [".mp4"])
                
                if video_file:
                    file_size = os.path.getsize(video_file)
                    filename = os.path.basename(video_file)
                    
                    return jsonify({
                        "status": "success",
                        "message": "视频生成完成",
                        "requestId": prompt_id,
                        "results": {
                            "videos": [{
                                "url": get_file_url(filename),
                                "filename": filename
                            }],
                            "video_size": f"{file_size} bytes"
                        },
                        "video_url": get_file_url(filename),
                        "video_filename": filename,
                        "video_size": f"{file_size} bytes"
                    })
                else:
                    return jsonify({
                        "status": "error",
                        "message": "未找到生成的视频文件",
                        "requestId": prompt_id
                    }), 500
            else:
                return jsonify({
                    "status": "error",
                    "message": "视频生成超时",
                    "requestId": prompt_id
                }), 500
        else:
            # 异步模式
            return jsonify({
                "prompt_id": prompt_id,
                "status": "processing",
                "message": "视频生成任务已提交"
            })
            
    except Exception as e:
        logger.error(f"视频生成失败: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/audio/status', methods=['POST'])
def check_audio_status():
    """检查音频生成状态"""
    try:
        data = request.get_json()
        request_id = data.get('request_id', '') or data.get('requestId', '')
        
        logger.info(f"收到音频状态检查请求: {request_id}")
        
        if not request_id:
            return jsonify({
                "status": "error",
                "message": "未提供request_id",
                "audio_data": 1
            }), 400
        
        # 检查队列状态
        try:
            response = requests.get(f"{COMFYUI_URL}/queue", timeout=5)
            if response.status_code != 200:
                logger.error(f"检查队列状态失败: {response.status_code}")
                return jsonify({
                    "requestId": request_id,
                    "status": "error",
                    "message": "无法检查队列状态",
                    "audio_data": 1
                }), 500
                
            queue_data = response.json()
            running = queue_data.get('queue_running', [])
            pending = queue_data.get('queue_pending', [])
            
            # 检查是否还在队列中
            in_queue = any(item[1] == request_id for item in running + pending)
            logger.info(f"任务是否在队列中: {in_queue}")
            
            if in_queue:
                return jsonify({
                    "requestId": request_id,
                    "status": "processing",
                    "message": "音频正在生成中",
                    "audio_data": 1
                })
                
        except requests.exceptions.RequestException as e:
            logger.error(f"请求队列状态异常: {e}")
            return jsonify({
                "requestId": request_id,
                "status": "error",
                "message": f"检查队列状态失败: {str(e)}",
                "audio_data": 1
            }), 500
            
        # 任务不在队列中，检查历史记录
        try:
            logger.info(f"检查历史记录: {request_id}")
            history_response = requests.get(f"{COMFYUI_URL}/history/{request_id}", timeout=5)
            logger.info(f"历史记录响应状态码: {history_response.status_code}")
            
            if history_response.status_code == 200:
                history_data = history_response.json()
                logger.info(f"历史记录数据: {history_data}")
                
                if request_id in history_data:
                    task_info = history_data[request_id]
                    status = task_info.get('status', {})
                    logger.info(f"任务状态: {status}")
                    
                    # 检查任务状态
                    if status.get('completed', False) and status.get('status_str') == 'success':
                        # 查找生成的音频文件
                        audio_file = find_latest_output_file("n8naudio", [".mp3"])
                        
                        if audio_file:
                            file_size = os.path.getsize(audio_file)
                            filename = os.path.basename(audio_file)
                            
                            with open(audio_file, 'rb') as f:
                                audio_data = base64.b64encode(f.read()).decode('utf-8')
                            
                            return jsonify({
                                "requestId": request_id,
                                "status": "success",
                                "message": "音频生成完成",
                                "audio_url": get_file_url(filename),
                                "filename": filename,
                                "audio_size": f"{file_size} bytes",
                                "audio_data": 1
                            })
                        else:
                            logger.error("未找到生成的音频文件")
                            return jsonify({
                                "requestId": request_id,
                                "status": "error",
                                "message": "未找到生成的音频文件",
                                "audio_data": 1
                            }), 500
                    else:
                        # 任务完成但可能失败
                        error_type = status.get('error_type', '未知错误')
                        status_str = status.get('status_str', '未知状态')
                        logger.error(f"任务失败: {error_type} (状态: {status_str})")
                        return jsonify({
                            "requestId": request_id,
                            "status": "error",
                            "message": f"音频生成失败: {error_type} (状态: {status_str})",
                            "audio_data": 1
                        }), 500
                else:
                    logger.error(f"未找到任务记录: {request_id}")
                    return jsonify({
                        "requestId": request_id,
                        "status": "error",
                        "message": "未找到任务记录",
                        "audio_data": 1
                    }), 404
            else:
                logger.error(f"获取历史记录失败: {history_response.status_code}")
                return jsonify({
                    "requestId": request_id,
                    "status": "error",
                    "message": "获取历史记录失败",
                    "audio_data": 1
                }), 500
                
        except requests.exceptions.RequestException as e:
            logger.error(f"请求历史记录异常: {e}")
            return jsonify({
                "requestId": request_id,
                "status": "error",
                "message": f"获取历史记录失败: {str(e)}",
                "audio_data": 1
            }), 500
            
    except Exception as e:
        import traceback
        logger.error(f"检查音频状态失败: {e}")
        logger.error(f"错误堆栈: {traceback.format_exc()}")
        return jsonify({
            "requestId": request_id if 'request_id' in locals() else '',
            "status": "error",
            "message": str(e),
            "audio_data": 1
        }), 500

@app.route('/api/video/status', methods=['POST'])
def check_video_status():
    """检查视频生成状态"""
    try:
        data = request.get_json()
        print("收到请求数据:", data, file=sys.stderr, flush=True)
        
        # 修改参数获取部分
        request_id = (data.get('prompt_id', '') or  # 首先检查 prompt_id
             data.get('request_id', '') or 
             data.get('requestId', '') or 
             data.get('video_prompt_id', ''))  # 支持多种参数名
        
        print("解析到的request_id:", request_id, file=sys.stderr, flush=True)
        
        if not request_id:
            return jsonify({
                "status": "error",
                "message": "未提供request_id"
            }), 400
        
        # 检查队列状态
        try:
            response = requests.get(f"{COMFYUI_URL}/queue", timeout=5)
            print("队列状态响应:", response.status_code, file=sys.stderr, flush=True)
            
            if response.status_code != 200:
                print("检查队列状态失败:", response.status_code, file=sys.stderr, flush=True)
                return jsonify({
                    "video_data": 1,
                    "requestId": request_id,
                    "status": "error",
                    "message": "无法检查队列状态"
                }), 500
                
            queue_data = response.json()
            running = queue_data.get('queue_running', [])
            pending = queue_data.get('queue_pending', [])
            
            # 检查是否还在队列中
            in_queue = any(item[1] == request_id for item in running + pending)
            print("任务是否在队列中:", in_queue, file=sys.stderr, flush=True)
            
            if in_queue:
                return jsonify({
                    "video_data": 1,
                    "requestId": request_id,
                    "status": "processing",
                    "message": "视频正在生成中"
                })
                
        except requests.exceptions.RequestException as e:
            print("请求队列状态异常:", e, file=sys.stderr, flush=True)
            return jsonify({
                "video_data": 1,
                "requestId": request_id,
                "status": "error",
                "message": f"检查队列状态失败: {str(e)}"
            }), 500
            
        # 任务不在队列中，检查历史记录
        try:
            print("检查历史记录:", request_id, file=sys.stderr, flush=True)
            history_response = requests.get(f"{COMFYUI_URL}/history/{request_id}", timeout=5)
            print("历史记录响应状态码:", history_response.status_code, file=sys.stderr, flush=True)
            
            if history_response.status_code == 200:
                history_data = history_response.json()
                print("历史记录数据:", history_data, file=sys.stderr, flush=True)
                
                if request_id in history_data:
                    task_info = history_data[request_id]
                    status = task_info.get('status', {})
                    print("任务状态:", status, file=sys.stderr, flush=True)
                    
                    # 检查任务状态
                    if status.get('completed', False) and status.get('status_str') == 'success':
                        # 从输出中查找视频文件
                        outputs = task_info.get('outputs', {})
                        print("任务输出:", outputs, file=sys.stderr, flush=True)
                        
                        # 查找SaveVideo节点的输出
                        video_info = None
                        for node_id, node_output in outputs.items():
                            print("检查节点", node_id, "输出:", node_output, file=sys.stderr, flush=True)
                            if 'images' in node_output and node_output.get('animated', [False])[0]:  # 确保是视频文件
                                video_info = node_output['images'][0]
                                print("找到视频信息:", video_info, file=sys.stderr, flush=True)
                                break
                        
                        if video_info:
                            filename = video_info['filename']
                            # 构建完整路径检查文件是否存在
                            video_path = os.path.join(COMFYUI_OUTPUT_DIR, filename)
                            print("检查视频文件:", video_path, file=sys.stderr, flush=True)
                            
                            if os.path.exists(video_path):
                                file_size = os.path.getsize(video_path)
                                print("视频文件存在，大小:", file_size, file=sys.stderr, flush=True)
                                
                                return jsonify({
                                    "requestId": request_id,
                                    "status": "success",
                                    "message": "视频生成完成",
                                    "results": {
                                        "videos": [{
                                            "url": get_file_url(filename),
                                            "filename": filename
                                        }],
                                        "video_size": f"{file_size} bytes"
                                    },
                                    "video_data": 1
                                })
                            else:
                                print("视频文件不存在:", video_path, file=sys.stderr, flush=True)
                                return jsonify({
                                    "video_data": 1,
                                    "requestId": request_id,
                                    "status": "error",
                                    "message": "视频文件不存在"
                                }), 500
                        else:
                            print("未在输出中找到视频信息", file=sys.stderr, flush=True)
                            return jsonify({
                                "video_data": 1,
                                "requestId": request_id,
                                "status": "error",
                                "message": "未在输出中找到视频信息"
                            }), 500
                    else:
                        # 任务完成但可能失败
                        error_type = status.get('error_type', '未知错误')
                        status_str = status.get('status_str', '未知状态')
                        print("任务失败:", error_type, "(状态:", status_str, ")", file=sys.stderr, flush=True)
                        return jsonify({
                            "video_data": 1,
                            "requestId": request_id,
                            "status": "error",
                            "message": f"视频生成失败: {error_type} (状态: {status_str})"
                        }), 500
                else:
                    print("未找到任务记录:", request_id, file=sys.stderr, flush=True)
                    return jsonify({
                        "video_data": 1,
                        "requestId": request_id,
                        "status": "error",
                        "message": "未找到任务记录"
                    }), 404
            else:
                print("获取历史记录失败:", history_response.status_code, file=sys.stderr, flush=True)
                return jsonify({
                    "video_data": 1,
                    "requestId": request_id,
                    "status": "error",
                    "message": "获取历史记录失败"
                }), 500
                
        except requests.exceptions.RequestException as e:
            print("请求历史记录异常:", e, file=sys.stderr, flush=True)
            return jsonify({
                "video_data": 1,
                "requestId": request_id,
                "status": "error",
                "message": f"获取历史记录失败: {str(e)}"
            }), 500
            
    except Exception as e:
        import traceback
        print("检查视频状态失败:", e, file=sys.stderr, flush=True)
        print("错误堆栈:", traceback.format_exc(), file=sys.stderr, flush=True)
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/video/merge', methods=['POST'])
def merge_videos():
    """合并多个视频为一个最终视频"""
    try:
        data = request.json
        video_urls = data.get('video_urls', [])
        output_filename = data.get('output_filename', f'final_video_{int(time.time())}')
        story_title = data.get('story_title', '故事视频')
        
        if not video_urls:
            return jsonify({
                "status": "error",
                "message": "没有提供视频URL"
            }), 400
        
        logger.info(f"开始合并 {len(video_urls)} 个视频")
        
        # 创建临时目录
        import tempfile
        temp_dir = tempfile.mkdtemp()
        
        # 下载所有视频文件
        video_files = []
        for i, url in enumerate(video_urls):
            if not url:
                continue
                
            video_file = os.path.join(temp_dir, f'scene_{i+1}.mp4')
            
            try:
                # 下载视频文件
                import urllib.request
                urllib.request.urlretrieve(url, video_file)
                video_files.append(video_file)
                logger.info(f"下载视频 {i+1}/{len(video_urls)}: {url[:50]}...")
            except Exception as e:
                logger.error(f"下载视频失败 {url}: {e}")
                continue
        
        if not video_files:
            return jsonify({
                "status": "error",
                "message": "没有成功下载任何视频文件"
            }), 400
        
        # 使用ffmpeg合并视频
        output_file = os.path.join(FUSION_OUTPUT_DIR, f'{output_filename}.mp4')
        
        # 创建文件列表
        filelist_path = os.path.join(temp_dir, 'filelist.txt')
        with open(filelist_path, 'w') as f:
            for video_file in video_files:
                f.write(f"file '{video_file}'\n")
        
        # 执行ffmpeg合并命令
        ffmpeg_cmd = [
            'ffmpeg', '-y',  # -y 覆盖输出文件
            '-f', 'concat',
            '-safe', '0',
            '-i', filelist_path,
            '-c', 'copy',  # 复制流，不重新编码
            output_file
        ]
        
        logger.info(f"执行ffmpeg命令: {' '.join(ffmpeg_cmd)}")
        
        import subprocess
        result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            # 获取文件信息
            file_size = os.path.getsize(output_file) if os.path.exists(output_file) else 0
            
            # 计算总时长
            total_duration = 0
            for url_data in video_urls:
                # 这里可以添加获取视频时长的逻辑
                total_duration += 8  # 假设每个视频8秒
            
            # 清理临时文件
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            
            return jsonify({
                "status": "success",
                "final_video_url": f"http://host.docker.internal:8001/output/{output_filename}.mp4",
                "filename": f"{output_filename}.mp4",
                "total_duration": total_duration,
                "file_size": f"{file_size / (1024*1024):.2f} MB",
                "merged_scenes": len(video_files),
                "story_title": story_title,
                "timestamp": datetime.now().isoformat()
            })
        else:
            logger.error(f"ffmpeg错误: {result.stderr}")
            # 清理临时文件
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            
            return jsonify({
                "status": "error",
                "message": f"视频合并失败: {result.stderr}"
            }), 500
            
    except Exception as e:
        logger.error(f"视频合并异常: {e}")
        return jsonify({
            "status": "error",
            "message": f"视频合并异常: {str(e)}"
        }), 500

@app.route('/output/<filename>')
def serve_output_file(filename):
    """提供输出文件的访问"""
    try:
        file_path = os.path.join(FUSION_OUTPUT_DIR, filename)
        if os.path.exists(file_path):
            from flask import send_file
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({"error": "文件不存在"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/status', methods=['GET'])
def api_status():
    """API状态检查"""
    try:
        # 检查ComfyUI连接
        response = requests.get(f"{COMFYUI_URL}/queue", timeout=5)
        comfyui_status = response.status_code == 200
        
        return jsonify({
            "status": "running",
            "comfyui_connected": comfyui_status,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    logger.info("启动本地ComfyUI API服务器...")
    logger.info(f"ComfyUI URL: {COMFYUI_URL}")
    logger.info(f"ComfyUI输出目录: {COMFYUI_OUTPUT_DIR}")
    logger.info(f"Fusion输出目录: {FUSION_OUTPUT_DIR}")
    
    app.run(host='0.0.0.0', port=8001, debug=True) 