#!/usr/bin/env python3
"""
项目配置文件
"""

import os
import warnings
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 服务配置 - 从环境变量读取，生产环境必须设置
# 可通过 docker-compose.yml 或环境变量配置
COMFYUI_URL = os.getenv('COMFYUI_URL')
if not COMFYUI_URL:
    warnings.warn("COMFYUI_URL environment variable not set, using placeholder. "
                  "Please set COMFYUI_URL in docker-compose.yml or environment variables.")
    COMFYUI_URL = "http://localhost:8188"  # 占位符，实际使用时必须通过环境变量设置
COMFYUI_API_PORT = int(os.getenv('COMFYUI_API_PORT', '8001'))
FUSION_API_PORT = int(os.getenv('FUSION_API_PORT', '8002'))

# API密钥 - 必须通过环境变量设置
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
SILICONFLOW_API_KEY = os.getenv('SILICONFLOW_API_KEY')

# 路径配置
WORKFLOWS_DIR = PROJECT_ROOT / 'src' / 'comfyui' / 'workflowsv2'
OUTPUT_DIR = PROJECT_ROOT / 'output'
TEMP_DIR = PROJECT_ROOT / 'temp'
LOGS_DIR = OUTPUT_DIR / 'logs'

# 工作流文件
AUDIO_WORKFLOW_PATH = WORKFLOWS_DIR / 'audio_workflowv2.json'
VIDEO_WORKFLOW_PATH = WORKFLOWS_DIR / 'video_workflowv2.json'

# 确保目录存在
for dir_path in [OUTPUT_DIR, TEMP_DIR, LOGS_DIR, OUTPUT_DIR / 'videos', OUTPUT_DIR / 'audio']:
    dir_path.mkdir(parents=True, exist_ok=True)

# 生成配置
DEFAULT_AUDIO_CONFIG = {
    'model': 'Index-TTS',
    'voice': 'default',
    'speed': 1.0,
    'timeout': 120
}

DEFAULT_VIDEO_CONFIG = {
    'model': 'Wan2.2-T2V-14B',
    'resolution': '1024x576',
    'duration': 5,
    'fps': 24,
    'timeout': 300
}

# 日志配置
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
    },
    'handlers': {
        'default': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.StreamHandler',
        },
        'file': {
            'level': 'DEBUG',
            'formatter': 'standard',
            'class': 'logging.FileHandler',
            'filename': str(LOGS_DIR / 'app.log'),
            'mode': 'a',
        },
    },
    'loggers': {
        '': {
            'handlers': ['default', 'file'],
            'level': 'DEBUG',
            'propagate': False
        }
    }
}
