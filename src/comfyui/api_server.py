#!/usr/bin/env python3
"""
ComfyUI API服务器
提供与SiliconFlow兼容的API接口
"""

import requests
import json
import time
import os
import sys
import tempfile
import subprocess
import shutil
import urllib.request
import uuid
import threading
import logging
import traceback
import warnings
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional, List
from flask import Flask, request, jsonify, send_file

app = Flask(__name__)

# ComfyUI配置 - 从环境变量读取，生产环境必须设置
# 可通过 docker-compose.yml 或环境变量配置
COMFYUI_URL = os.getenv("COMFYUI_URL")
if not COMFYUI_URL:
    warnings.warn("COMFYUI_URL environment variable not set, using placeholder. "
                  "Please set COMFYUI_URL in docker-compose.yml or environment variables.")
    COMFYUI_URL = "http://localhost:8188"  # 占位符，实际使用时必须通过环境变量设置

# 公共访问域名（用于生成下载地址）
PUBLIC_API_BASE_URL = os.getenv("PUBLIC_API_BASE_URL", "http://localhost:8001")

# 工作流文件路径
AUDIO_WORKFLOW_PATH = os.getenv("AUDIO_WORKFLOW_PATH", "/app/workflowv2/audio_storyv2.json")
VIDEO_WORKFLOW_PATH = os.getenv("VIDEO_WORKFLOW_PATH", "/app/workflowv2/video_storyv2.json")

# 输出目录
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "/app/output")
Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

# 任务与n8n配置
N8N_BASE_URL = os.getenv("N8N_BASE_URL", "http://n8n:5678").rstrip('/')
N8N_API_BASE_URL = f"{N8N_BASE_URL}/api/v1"
N8N_API_KEY = os.getenv("N8N_API_KEY")
N8N_STORY_WORKFLOW_NAME = os.getenv("N8N_STORY_WORKFLOW_NAME", "story_final_from_scenes")
N8N_STORY_WEBHOOK_URL = os.getenv("N8N_STORY_WEBHOOK_URL", f"{N8N_BASE_URL}/webhook/story_final_v2")
N8N_EXECUTION_LOOKUP_TIMEOUT = float(os.getenv("N8N_EXECUTION_LOOKUP_TIMEOUT", "60"))
N8N_EXECUTION_POLL_INTERVAL = float(os.getenv("N8N_EXECUTION_POLL_INTERVAL", "5"))
N8N_EXECUTION_POLL_TIMEOUT = float(os.getenv("N8N_EXECUTION_POLL_TIMEOUT", "900"))
TASK_CACHE_SIZE = int(os.getenv("TASK_CACHE_SIZE", "100"))
FUSION_PUBLIC_BASE_URL = os.getenv("FUSION_PUBLIC_BASE_URL", PUBLIC_API_BASE_URL.replace(":8001", ":8002"))


def _isoformat(dt: datetime) -> str:
    if not isinstance(dt, datetime):
        return str(dt)
    return dt.replace(microsecond=0).isoformat() + 'Z'


# 任务状态存储
@dataclass
class TaskRecord:
    task_id: str
    workflow_execution_id: Optional[str] = None
    status: str = "queued"
    message: str = "任务已创建"
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    scenes: List[Dict[str, Any]] = field(default_factory=list)
    payload: Dict[str, Any] = field(default_factory=dict)
    workflow_id: Optional[str] = None
    audio_results: List[Dict[str, Any]] = field(default_factory=list)
    video_results: List[Dict[str, Any]] = field(default_factory=list)
    fusion_results: List[Dict[str, Any]] = field(default_factory=list)
    final_result: Optional[Dict[str, Any]] = None
    fusion_video_urls: List[str] = field(default_factory=list)
    final_video_url: Optional[str] = None
    error: Optional[str] = None
    raw_execution: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "taskId": self.task_id,
            "status": self.status,
            "message": self.message,
            "workflowExecutionId": self.workflow_execution_id,
            "workflowId": self.workflow_id,
            "createdAt": _isoformat(self.created_at),
            "updatedAt": _isoformat(self.updated_at),
            "scenes": self.scenes,
            "payload": self.payload,
            "audioResults": self.audio_results,
            "videoResults": self.video_results,
            "fusionResults": self.fusion_results,
            "fusionVideoUrls": self.fusion_video_urls,
            "finalVideoUrl": self.final_video_url,
            "finalResult": self.final_result,
            "error": self.error,
        }


TASKS: "OrderedDict[str, TaskRecord]" = OrderedDict()
TASK_LOCK = threading.Lock()
WORKFLOW_CACHE: Dict[str, Any] = {"id": None, "fetched_at": None}

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

POLL_STATUS_MAP = {
    "new": "queued",
    "waiting": "running",
    "running": "running",
    "canceled": "failed",
    "error": "failed",
    "success": "completed",
}


def _parse_datetime(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        if value.endswith('Z'):
            value = value[:-1] + '+00:00'
        return datetime.fromisoformat(value)
    except Exception:
        return None


def _make_n8n_headers() -> Dict[str, str]:
    if not N8N_API_KEY:
        raise RuntimeError("N8N_API_KEY is not configured")
    return {"X-N8N-API-KEY": N8N_API_KEY}


def _prune_tasks_locked() -> None:
    while len(TASKS) > TASK_CACHE_SIZE:
        TASKS.popitem(last=False)


def _save_task(task: TaskRecord) -> None:
    with TASK_LOCK:
        TASKS[task.task_id] = task
        _prune_tasks_locked()


def _get_task(task_id: str) -> Optional[TaskRecord]:
    with TASK_LOCK:
        return TASKS.get(task_id)


def _update_task(task: TaskRecord, **kwargs: Any) -> None:
    for key, value in kwargs.items():
        setattr(task, key, value)
    task.updated_at = datetime.utcnow()


def _set_task_status(task: TaskRecord, status: str, message: Optional[str] = None) -> None:
    task.status = status
    if message is not None:
        task.message = message
    task.updated_at = datetime.utcnow()


def _ensure_workflow_id() -> str:
    cached_id = WORKFLOW_CACHE.get("id")
    fetched_at = WORKFLOW_CACHE.get("fetched_at")
    if cached_id and fetched_at and (datetime.utcnow() - fetched_at).total_seconds() < 300:
        return cached_id

    headers = _make_n8n_headers()
    try:
        response = requests.get(
            f"{N8N_API_BASE_URL}/workflows",
            headers=headers,
            timeout=15,
        )
        response.raise_for_status()
        payload = response.json()
        workflows = payload.get("data") if isinstance(payload, dict) else payload
        if not workflows:
            raise RuntimeError("No workflows returned from n8n")
        for workflow in workflows:
            if workflow.get("name") == N8N_STORY_WORKFLOW_NAME:
                workflow_id = workflow.get("id")
                if workflow_id:
                    WORKFLOW_CACHE["id"] = workflow_id
                    WORKFLOW_CACHE["fetched_at"] = datetime.utcnow()
                    return workflow_id
        raise RuntimeError(f"Workflow '{N8N_STORY_WORKFLOW_NAME}' not found in n8n")
    except Exception as exc:
        logger.error("Failed to load workflow info: %s", exc)
        raise


def _list_executions(workflow_id: str, limit: int = 5) -> List[Dict[str, Any]]:
    headers = _make_n8n_headers()
    params = {"limit": limit}
    try:
        response = requests.get(
            f"{N8N_API_BASE_URL}/executions",
            headers=headers,
            params=params,
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        executions = data.get("data") if isinstance(data, dict) else data
        if not executions:
            return []
        return [ex for ex in executions if ex.get("workflowId") == workflow_id]
    except Exception as exc:
        logger.warning("Failed to list executions: %s", exc)
        return []


def _fetch_execution(execution_id: str, include_data: bool = True) -> Optional[Dict[str, Any]]:
    headers = _make_n8n_headers()
    params = {"includeData": "true"} if include_data else None
    try:
        response = requests.get(
            f"{N8N_API_BASE_URL}/executions/{execution_id}",
            headers=headers,
            params=params,
            timeout=30,
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        logger.warning("Failed to fetch execution %s: %s", execution_id, exc)
        return None


def _find_recent_execution(workflow_id: str, started_after: datetime, previous_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
    executions = _list_executions(workflow_id, limit=10)
    for execution in executions:
        exec_id = execution.get("id")
        if exec_id is None:
            continue
        try:
            exec_id_int = int(exec_id)
        except ValueError:
            exec_id_int = None
        if previous_id is not None and exec_id_int is not None and exec_id_int <= previous_id:
            continue
        started_at = _parse_datetime(execution.get("startedAt"))
        if started_at and started_at + timedelta(seconds=1) < started_after:
            continue
        return execution
    return None


def _normalize_public_url(url: Optional[str]) -> Optional[str]:
    if not url:
        return url
    trimmed = url.strip()
    if trimmed.startswith("http://fusion_api:8002"):
        base = FUSION_PUBLIC_BASE_URL.rstrip('/')
        return trimmed.replace("http://fusion_api:8002", base)
    if trimmed.startswith("http://comfyui_api:8001"):
        base = PUBLIC_API_BASE_URL.rstrip('/')
        return trimmed.replace("http://comfyui_api:8001", base)
    return trimmed


def _normalize_url_fields(records: List[Dict[str, Any]], *keys: str) -> None:
    for item in records or []:
        if not isinstance(item, dict):
            continue
        for key in keys:
            if key not in item or item[key] in (None, ''):
                continue
            value = item[key]
            if isinstance(value, list):
                item[key] = [_normalize_public_url(str(v)) for v in value if v]
            else:
                item[key] = _normalize_public_url(str(value))


def _collect_node_results(run_data: Dict[str, Any], node_name: str) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for entry in run_data.get(node_name, []) or []:
        data = entry.get("data", {})
        for branch in data.get("main", []) or []:
            for item in branch or []:
                if isinstance(item, dict) and "json" in item:
                    results.append(item["json"])
    return results


def _extract_run_outputs(run_data: Dict[str, Any]) -> Dict[str, Any]:
    outputs: Dict[str, Any] = {
        "scenes": _collect_node_results(run_data, "解析分镜输入"),
        "audio_submissions": _collect_node_results(run_data, "提交音频生成"),
        "video_submissions": _collect_node_results(run_data, "提交视频生成"),
        "audio_status": _collect_node_results(run_data, "检查音频状态"),
        "video_status": _collect_node_results(run_data, "检查视频状态"),
        "fusion_tasks": _collect_node_results(run_data, "提交融合任务"),
        "final_merge": _collect_node_results(run_data, "合并最终视频"),
    }

    fusion_urls: List[str] = []
    for item in outputs["fusion_tasks"]:
        if isinstance(item, dict):
            if "fusion_video_urls" in item and isinstance(item["fusion_video_urls"], list):
                fusion_urls.extend(item["fusion_video_urls"])
            if "task_id" in item:
                fusion_urls.append(_normalize_public_url(f"http://fusion_api:8002/api/fusion/download/{item['task_id']}"))
    for item in outputs["final_merge"]:
        if isinstance(item, dict):
            if "fusion_video_urls" in item and isinstance(item["fusion_video_urls"], list):
                fusion_urls.extend(item["fusion_video_urls"])
    fusion_urls = [_normalize_public_url(url) for url in fusion_urls if url]

    final_video_url = None
    final_result = None
    for item in outputs["final_merge"]:
        if isinstance(item, dict):
            final_result = item
            for key in ("final_video_url", "finalVideoUrl", "video_url", "videoUrl"):
                value = item.get(key)
                if value:
                    final_video_url = _normalize_public_url(value)
                    break
            if final_video_url:
                break

    return {
        "fusion_video_urls": [url for url in fusion_urls if url],
        "final_video_url": final_video_url,
        "final_result": final_result,
        "audio_results": outputs["audio_status"] or outputs["audio_submissions"],
        "video_results": outputs["video_status"] or outputs["video_submissions"],
        "fusion_tasks": outputs["fusion_tasks"],
        "audio_submissions": outputs["audio_submissions"],
        "video_submissions": outputs["video_submissions"],
        "scenes": outputs["scenes"],
    }


def _start_task_monitor(task: TaskRecord, workflow_id: str, started_at: datetime, previous_id: Optional[int]) -> None:
    thread = threading.Thread(
        target=_monitor_task,
        args=(task.task_id, workflow_id, started_at, previous_id),
        daemon=True,
        name=f"task-monitor-{task.task_id[:8]}",
    )
    thread.start()


def _monitor_task(task_id: str, workflow_id: str, started_at: datetime, previous_id: Optional[int]) -> None:
    try:
        task = _get_task(task_id)
        if not task:
            return

        execution = None
        lookup_deadline = time.time() + N8N_EXECUTION_LOOKUP_TIMEOUT
        execution_id = task.workflow_execution_id
        while execution_id is None and time.time() < lookup_deadline:
            candidate = _find_recent_execution(workflow_id, started_at, previous_id)
            if candidate:
                execution_id = candidate.get("id")
                task.workflow_execution_id = execution_id
                task.workflow_id = candidate.get("workflowId")
                task.status = "running"
                task.message = "n8n workflow started"
                task.updated_at = datetime.utcnow()
                break
            time.sleep(1)

        if execution_id is None:
            _set_task_status(task, "failed", "未能找到对应的n8n执行记录")
            return

        poll_deadline = time.time() + N8N_EXECUTION_POLL_TIMEOUT
        while time.time() < poll_deadline:
            execution = _fetch_execution(execution_id, include_data=True)
            if execution:
                status = execution.get("status")
                mapped_status = POLL_STATUS_MAP.get(status or "", "running")
                if mapped_status != task.status:
                    task.status = mapped_status
                    task.message = f"n8n状态: {status}"
                task.workflow_execution_id = execution_id
                task.workflow_id = execution.get("workflowId") or workflow_id
                task.updated_at = datetime.utcnow()

                if status == "success":
                    run_data = execution.get("data", {}).get("resultData", {}).get("runData", {})
                    outputs = _extract_run_outputs(run_data)
                    task.audio_results = outputs.get("audio_results", [])
                    task.video_results = outputs.get("video_results", [])
                    task.fusion_results = outputs.get("fusion_tasks", [])
                    _normalize_url_fields(task.audio_results, 'audio_url', 'url')
                    _normalize_url_fields(task.video_results, 'video_url', 'url')
                    _normalize_url_fields(task.fusion_results, 'fusion_video_urls', 'video_url', 'url')
                    fusion_urls = outputs.get("fusion_video_urls", [])
                    task.fusion_video_urls = [_normalize_public_url(url) for url in fusion_urls if url]
                    task.final_result = outputs.get("final_result")
                    if isinstance(task.final_result, dict):
                        _normalize_url_fields([task.final_result], 'final_video_url', 'video_url', 'url')
                    task.final_video_url = outputs.get("final_video_url")
                    if task.final_video_url:
                        task.status = "completed"
                        task.message = "视频生成完成"
                    else:
                        task.status = "fusing"
                        task.message = "等待最终视频合并"
                    task.raw_execution = execution
                    return

                if status == "error":
                    error_info = execution.get("data", {}).get("resultData", {}).get("error")
                    if isinstance(error_info, dict):
                        task.error = error_info.get("description") or error_info.get("message")
                    else:
                        task.error = str(error_info)
                    task.status = "failed"
                    task.message = task.error or "n8n执行失败"
                    task.raw_execution = execution
                    return

            time.sleep(N8N_EXECUTION_POLL_INTERVAL)

        if task.status not in {"completed", "failed"}:
            task.status = "failed"
            task.message = "轮询n8n执行超时"
            task.error = task.message
    except Exception as exc:
        logger.error("Error monitoring task %s: %s", task_id, exc)
        task = _get_task(task_id)
        if task:
            task.status = "failed"
            task.message = "监控任务时发生异常"
            task.error = str(exc)
            task.raw_execution = None
    finally:
        task = _get_task(task_id)
        if task:
            task.updated_at = datetime.utcnow()



def _normalize_generate_payload(data: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("请求体必须是JSON对象")
    normalized = dict(data)
    scenes = normalized.get("scenes")
    if scenes is None:
        raise ValueError("缺少scenes字段")
    if isinstance(scenes, str):
        try:
            scenes = json.loads(scenes)
        except Exception as exc:
            raise ValueError(f"scenes字段不是有效的JSON字符串: {exc}")
    if isinstance(scenes, dict):
        scenes = scenes.get("scenes") or list(scenes.values())
    if not isinstance(scenes, list):
        raise ValueError("scenes字段必须是数组")
    cleaned_scenes: List[Dict[str, Any]] = []
    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError(f"第 {index + 1} 个分镜数据格式错误")
        cleaned = dict(scene)
        cleaned.setdefault("scene_id", cleaned.get("sceneId") or index + 1)
        if cleaned.get("duration") is not None:
            try:
                cleaned["duration"] = int(cleaned["duration"])
            except Exception:
                cleaned["duration"] = cleaned.get("duration")
        cleaned_scenes.append(cleaned)
    normalized["scenes"] = cleaned_scenes
    return normalized


def _list_tasks() -> List[Dict[str, Any]]:
    with TASK_LOCK:
        return [task.to_dict() for task in TASKS.values()][::-1]


def get_file_url(filename):
    """生成文件访问URL"""
    return f"{COMFYUI_URL}/view?filename={filename}"

def get_output_file_url(filename):
    """生成输出文件访问URL"""
    base = PUBLIC_API_BASE_URL.rstrip('/')
    return f"{base}/output/{filename}"

@app.route('/api/status')
def check_status():
    """检查服务状态"""
    return jsonify({
        "comfyui_url": COMFYUI_URL,
        "status": "running"
    })

@app.route('/api/drama/generate-video', methods=['POST'])
def generate_video_task():
    try:
        payload = request.get_json(force=True, silent=False)
    except Exception:
        return jsonify({"error": "请求体必须是JSON"}), 400

    if payload is None:
        return jsonify({"error": "请求体必须是JSON"}), 400

    try:
        normalized_payload = _normalize_generate_payload(payload)
        scenes = normalized_payload["scenes"]
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    start_time = datetime.utcnow()
    try:
        workflow_id = _ensure_workflow_id()
    except Exception as exc:
        logger.error("无法获取n8n工作流信息: %s", exc)
        return jsonify({"error": "无法获取n8n工作流信息"}), 500

    previous_id = None
    recent = _list_executions(workflow_id, limit=1)
    if recent:
        try:
            previous_id = int(recent[0].get('id'))
        except Exception:
            previous_id = None

    task_id = str(uuid.uuid4())
    normalized_payload.setdefault('taskId', task_id)
    normalized_payload.setdefault('task_id', task_id)

    task = TaskRecord(
        task_id=task_id,
        status='queued',
        message='任务已创建，准备提交至n8n',
        scenes=scenes,
        payload=normalized_payload,
        workflow_id=workflow_id,
    )
    _save_task(task)

    try:
        response = requests.post(
            N8N_STORY_WEBHOOK_URL,
            json=normalized_payload,
            timeout=30,
        )
        response.raise_for_status()
    except Exception as exc:
        logger.error("触发n8n webhook失败: %s", exc)
        _set_task_status(task, 'failed', '触发n8n工作流失败')
        task.error = str(exc)
        _save_task(task)
        return jsonify(task.to_dict()), 502

    _set_task_status(task, 'queued', 'n8n已接收任务')
    _save_task(task)
    _start_task_monitor(task, workflow_id, start_time, previous_id)

    return jsonify(task.to_dict()), 202


@app.route('/api/multimodal/task/<task_id>', methods=['GET'])
def get_multimodal_task(task_id: str):
    task = _get_task(task_id)
    if not task:
        return jsonify({"error": "任务不存在"}), 404
    result = task.to_dict()
    if request.args.get('includeExecution') == 'true' and task.raw_execution:
        result['execution'] = task.raw_execution
    return jsonify(result)


@app.route('/api/multimodal/tasks', methods=['GET'])
def list_multimodal_tasks():
    return jsonify({"tasks": _list_tasks()})


@app.route('/api/multimodal/works', methods=['GET'])
def list_multimodal_works():
    videos_dir = Path(OUTPUT_DIR) / 'videos'
    works: List[Dict[str, Any]] = []
    if videos_dir.exists():
        for video_path in sorted(videos_dir.glob('*')):
            if not video_path.is_file():
                continue
            url_base = PUBLIC_API_BASE_URL.rstrip('/')
            works.append({
                'name': video_path.name,
                'url': f"{url_base}/output/videos/{video_path.name}",
                'size': video_path.stat().st_size,
                'modifiedAt': _isoformat(datetime.utcfromtimestamp(video_path.stat().st_mtime)),
            })
    return jsonify({'works': works})


@app.route('/api/audio/speech', methods=['POST'])
def generate_audio():
    """生成音频 - 兼容SiliconFlow API"""
    try:
        data = request.get_json()
        text = data.get('input', '')
        
        print(f"收到音频生成请求: text={text}", file=sys.stderr)
        
        if not text:
            return jsonify({"error": "缺少input参数"}), 400
        
        # 加载音频工作流
        print(f"尝试加载工作流: {AUDIO_WORKFLOW_PATH}", file=sys.stderr)
        try:
            with open(AUDIO_WORKFLOW_PATH, 'r', encoding='utf-8') as f:
                workflow = json.load(f)
                print(f"成功加载工作流: {len(workflow)} 个节点", file=sys.stderr)
        except Exception as e:
            print(f"加载工作流失败: {e}", file=sys.stderr)
            return jsonify({"error": "加载音频工作流失败"}), 500
        
        # 更新工作流参数
        try:
            # 设置文本
            if "3" in workflow and "inputs" in workflow["3"]:
                workflow["3"]["inputs"]["text"] = text
                print(f"设置文本: {text}", file=sys.stderr)
            
            # 更新 seed
            if "3" in workflow and "inputs" in workflow["3"]:
                workflow["3"]["inputs"]["seed"] = int(time.time())
                print(f"设置 seed: {workflow['3']['inputs']['seed']}", file=sys.stderr)
        except Exception as e:
            print(f"更新工作流参数失败: {e}", file=sys.stderr)
            return jsonify({"error": "更新工作流参数失败"}), 500
        
        # 提交工作流
        try:
            print("准备提交工作流到 ComfyUI", file=sys.stderr)
            print(f"工作流数据: {json.dumps(workflow, ensure_ascii=False)}", file=sys.stderr)
            
            response = requests.post(
                f"{COMFYUI_URL}/prompt",
                json={"prompt": workflow},
                timeout=30
            )
            
            print(f"ComfyUI响应状态码: {response.status_code}", file=sys.stderr)
            print(f"ComfyUI响应内容: {response.text}", file=sys.stderr)
            
            if response.status_code == 200:
                prompt_id = response.json().get('prompt_id')
                print(f"工作流提交成功，prompt_id: {prompt_id}", file=sys.stderr)
                return jsonify({
                    "prompt_id": prompt_id,
                    "status": "processing",
                    "message": "音频生成任务已提交"
                })
            else:
                print(f"工作流提交失败: {response.status_code} - {response.text}", file=sys.stderr)
                return jsonify({
                    "status": "error",
                    "message": "工作流提交失败"
                }), 500
                
        except Exception as e:
            print(f"提交工作流异常: {e}", file=sys.stderr)
            return jsonify({
                "status": "error",
                "message": str(e)
            }), 500
        
    except Exception as e:
        print(f"生成音频任务异常: {e}", file=sys.stderr)
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/video/submit', methods=['POST'])
def submit_video():
    """提交视频生成任务 - 兼容SiliconFlow API"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')
        duration = data.get("duration", 25)  # 默认25秒
        
        print(f"收到视频生成请求: prompt={prompt}, duration={duration}", file=sys.stderr)
        
        if not prompt:
            return jsonify({"error": "缺少prompt参数"}), 400
        
        # 加载视频工作流
        print(f"尝试加载工作流: {VIDEO_WORKFLOW_PATH}", file=sys.stderr)
        try:
            with open(VIDEO_WORKFLOW_PATH, 'r', encoding='utf-8') as f:
                workflow = json.load(f)
                print(f"成功加载工作流: {len(workflow)} 个节点", file=sys.stderr)
        except Exception as e:
            print(f"加载工作流失败: {e}", file=sys.stderr)
            return jsonify({"error": "加载视频工作流失败"}), 500
        
        # 更新工作流参数
        try:
            # 设置视频长度
            latent_keys = ["61", "74", "55"]
            latent_key = next((k for k in latent_keys if k in workflow and "inputs" in workflow[k]), None)
            if latent_key:
                workflow[latent_key]["inputs"]["length"] = duration * 24 + 1
                print(f"设置视频长度: {workflow[latent_key]['inputs']['length']} 帧 (节点 {latent_key})", file=sys.stderr)
            else:
                print("⚠️ 未找到可更新的视频长度节点", file=sys.stderr)
            
            # 设置正向提示词
            positive_keys = ["89", "6"]
            positive_key = next((k for k in positive_keys if k in workflow and "inputs" in workflow[k]), None)
            if positive_key:
                workflow[positive_key]["inputs"]["text"] = prompt
                print(f"设置正向提示词 (节点 {positive_key}): {prompt}", file=sys.stderr)
            else:
                print("⚠️ 未找到正向提示词节点", file=sys.stderr)
            
            # 更新 seed/噪声种子
            seed_updated = False
            for key in ["57", "3", "81", "78"]:
                if key in workflow and "inputs" in workflow[key] and any(field.endswith("seed") for field in workflow[key]["inputs"]):
                    for field in ["seed", "noise_seed"]:
                        if field in workflow[key]["inputs"]:
                            workflow[key]["inputs"][field] = int(time.time())
                            print(f"设置 {field} (节点 {key}): {workflow[key]['inputs'][field]}", file=sys.stderr)
                            seed_updated = True
            if not seed_updated:
                print("⚠️ 未找到需要更新的seed字段", file=sys.stderr)
        except Exception as e:
            print(f"更新工作流参数失败: {e}", file=sys.stderr)
            return jsonify({"error": "更新工作流参数失败"}), 500
        
        # 提交工作流
        try:
            print("准备提交工作流到 ComfyUI", file=sys.stderr)
            print(f"工作流数据: {json.dumps(workflow, ensure_ascii=False)}", file=sys.stderr)
            
            response = requests.post(
                f"{COMFYUI_URL}/prompt",
                json={"prompt": workflow},
                timeout=30
            )
            
            print(f"ComfyUI响应状态码: {response.status_code}", file=sys.stderr)
            print(f"ComfyUI响应内容: {response.text}", file=sys.stderr)
            
            if response.status_code == 200:
                prompt_id = response.json().get('prompt_id')
                print(f"工作流提交成功，prompt_id: {prompt_id}", file=sys.stderr)
                return jsonify({
                    "prompt_id": prompt_id,
                    "status": "processing",
                    "message": "视频生成任务已提交"
                })
            else:
                print(f"工作流提交失败: {response.status_code} - {response.text}", file=sys.stderr)
                return jsonify({
                    "status": "error",
                    "message": "工作流提交失败"
                }), 500
                
        except Exception as e:
            print(f"提交工作流异常: {e}", file=sys.stderr)
            return jsonify({
                "status": "error",
                "message": str(e)
            }), 500
        
    except Exception as e:
        print(f"提交视频任务异常: {e}", file=sys.stderr)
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
        
        print(f"收到音频状态检查请求: {request_id}", file=sys.stderr)
        
        if not request_id:
            return jsonify({
                "status": "error",
                "message": "未提供request_id",
                "audio_data": 1
            }), 400
        
        # 检查队列状态
        try:
            response = requests.get(f"{COMFYUI_URL}/queue", timeout=5)
            print(f"队列状态响应: {response.status_code}", file=sys.stderr)
            
            if response.status_code != 200:
                print(f"检查队列状态失败: {response.status_code}", file=sys.stderr)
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
            print(f"任务是否在队列中: {in_queue}", file=sys.stderr)
            
            if in_queue:
                return jsonify({
                    "requestId": request_id,
                    "status": "processing",
                    "message": "音频正在生成中",
                    "audio_data": 1
                })
                
        except requests.exceptions.RequestException as e:
            print(f"请求队列状态异常: {e}", file=sys.stderr)
            return jsonify({
                "requestId": request_id,
                "status": "error",
                "message": f"检查队列状态失败: {str(e)}",
                "audio_data": 1
            }), 500
            
        # 任务不在队列中，检查历史记录
        try:
            print(f"检查历史记录: {request_id}", file=sys.stderr)
            history_response = requests.get(f"{COMFYUI_URL}/history/{request_id}", timeout=5)
            print(f"历史记录响应状态码: {history_response.status_code}", file=sys.stderr)
            
            if history_response.status_code == 200:
                history_data = history_response.json()
                print(f"历史记录数据: {history_data}", file=sys.stderr)
                
                if request_id in history_data:
                    task_info = history_data[request_id]
                    status = task_info.get('status', {})
                    print(f"任务状态: {status}", file=sys.stderr)
                    
                    # 检查任务状态
                    if status.get('completed', False) and status.get('status_str') == 'success':
                        # 从输出中查找音频文件
                        outputs = task_info.get('outputs', {})
                        print(f"任务输出: {outputs}", file=sys.stderr)
                        
                        # 查找音频文件
                        audio_info = None
                        for node_id, node_output in outputs.items():
                            if 'audio' in node_output:
                                audio_info = node_output['audio'][0]
                                break
                        
                        if audio_info:
                            filename = audio_info['filename']
                            return jsonify({
                                "requestId": request_id,
                                "status": "success",
                                "message": "音频生成完成",
                                "audio_url": get_file_url(filename),
                                "filename": filename,
                                "audio_data": 1
                            })
                        else:
                            print("未找到生成的音频文件", file=sys.stderr)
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
                        print(f"任务失败: {error_type} (状态: {status_str})", file=sys.stderr)
                        return jsonify({
                            "requestId": request_id,
                            "status": "error",
                            "message": f"音频生成失败: {error_type} (状态: {status_str})",
                            "audio_data": 1
                        }), 500
                else:
                    print(f"未找到任务记录: {request_id}", file=sys.stderr)
                    return jsonify({
                        "requestId": request_id,
                        "status": "error",
                        "message": "未找到任务记录",
                        "audio_data": 1
                    }), 404
            else:
                print(f"获取历史记录失败: {history_response.status_code}", file=sys.stderr)
                return jsonify({
                    "requestId": request_id,
                    "status": "error",
                    "message": "获取历史记录失败",
                    "audio_data": 1
                }), 500
                
        except requests.exceptions.RequestException as e:
            print(f"请求历史记录异常: {e}", file=sys.stderr)
            return jsonify({
                "requestId": request_id,
                "status": "error",
                "message": f"获取历史记录失败: {str(e)}",
                "audio_data": 1
            }), 500
            
    except Exception as e:
        print(f"检查音频状态失败: {e}", file=sys.stderr)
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
        request_id = (data.get('prompt_id', '') or  # 首先检查 prompt_id
             data.get('request_id', '') or 
             data.get('requestId', '') or 
             data.get('video_prompt_id', ''))  # 支持多种参数名
        
        print("解析到的request_id:", request_id, file=sys.stderr)
        
        if not request_id:
            return jsonify({
                "status": "error",
                "message": "未提供request_id",
                "video_data": 1
            }), 400
        
        # 检查队列状态
        try:
            response = requests.get(f"{COMFYUI_URL}/queue", timeout=5)
            print("队列状态响应:", response.status_code, file=sys.stderr)
            
            if response.status_code != 200:
                print("检查队列状态失败:", response.status_code, file=sys.stderr)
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
            print("任务是否在队列中:", in_queue, file=sys.stderr)
            
            if in_queue:
                return jsonify({
                    "video_data": 1,
                    "requestId": request_id,
                    "status": "processing",
                    "message": "视频正在生成中"
                })
                
        except requests.exceptions.RequestException as e:
            print("请求队列状态异常:", e, file=sys.stderr)
            return jsonify({
                "video_data": 1,
                "requestId": request_id,
                "status": "error",
                "message": f"检查队列状态失败: {str(e)}"
            }), 500
            
        # 任务不在队列中，检查历史记录
        try:
            print("检查历史记录:", request_id, file=sys.stderr)
            history_response = requests.get(f"{COMFYUI_URL}/history/{request_id}", timeout=5)
            print("历史记录响应状态码:", history_response.status_code, file=sys.stderr)
            
            if history_response.status_code == 200:
                history_data = history_response.json()
                print("历史记录数据:", history_data, file=sys.stderr)
                
                if request_id in history_data:
                    task_info = history_data[request_id]
                    status = task_info.get('status', {})
                    print("任务状态:", status, file=sys.stderr)
                    
                    # 检查任务状态
                    if status.get('completed', False) and status.get('status_str') == 'success':
                        # 从输出中查找视频文件
                        outputs = task_info.get('outputs', {})
                        print("任务输出:", outputs, file=sys.stderr)
                        
                        # 查找视频文件
                        for node_id, node_output in outputs.items():
                            if 'images' in node_output:
                                video_info = node_output['images'][0]
                                filename = video_info.get('filename', '')
                                
                                print(f"找到视频文件: {filename}", file=sys.stderr)
                                
                                return jsonify({
                                    "requestId": request_id,
                                    "status": "success",
                                    "message": "视频生成完成",
                                    "results": {
                                        "videos": [{
                                            "url": get_file_url(filename),
                                            "filename": filename
                                        }]
                                    },
                                    "video_data": 1
                                })
                        
                        # 如果没有找到视频文件
                        return jsonify({
                            "requestId": request_id,
                            "status": "error",
                            "message": "未找到生成的视频文件",
                            "video_data": 1
                        }), 500
                        
                    else:
                        # 任务完成但可能失败
                        error_type = status.get('error_type', '未知错误')
                        status_str = status.get('status_str', '未知状态')
                        print(f"任务失败: {error_type} (状态: {status_str})", file=sys.stderr)
                        return jsonify({
                            "requestId": request_id,
                            "status": "error",
                            "message": f"视频生成失败: {error_type} (状态: {status_str})",
                            "video_data": 1
                        }), 500
                else:
                    print(f"未找到任务记录: {request_id}", file=sys.stderr)
                    return jsonify({
                        "requestId": request_id,
                        "status": "error",
                        "message": "未找到任务记录",
                        "video_data": 1
                    }), 404
            else:
                print(f"获取历史记录失败: {history_response.status_code}", file=sys.stderr)
                return jsonify({
                    "requestId": request_id,
                    "status": "error",
                    "message": "获取历史记录失败",
                    "video_data": 1
                }), 500
                
        except requests.exceptions.RequestException as e:
            print(f"请求历史记录异常: {e}", file=sys.stderr)
            return jsonify({
                "requestId": request_id,
                "status": "error",
                "message": f"获取历史记录失败: {str(e)}",
                "video_data": 1
            }), 500
            
    except Exception as e:
        print(f"检查视频状态失败: {e}", file=sys.stderr)
        return jsonify({
            "requestId": request_id if 'request_id' in locals() else '',
            "status": "error",
            "message": str(e),
            "video_data": 1
        }), 500

@app.route('/api/video/merge', methods=['POST'])
def merge_videos():
    """合并多个视频为一个最终视频"""
    try:
        data = request.json
        print(f"收到视频合并请求: {data}", file=sys.stderr)
        
        # 支持多种数据格式
        if isinstance(data, list) and len(data) > 0:
            # 如果是数组格式，取第一个元素
            merge_data = data[0]
        else:
            merge_data = data
        
        # 获取视频URL列表
        video_urls = merge_data.get('fusion_video_urls', [])
        task_ids = merge_data.get('task_ids', [])
        total_scenes = merge_data.get('total_scenes', len(video_urls))
        story_title = merge_data.get('story_title', '故事视频')
        timestamp = merge_data.get('timestamp', datetime.now().isoformat())
        
        # 生成输出文件名
        output_filename = f"final_story_video_{timestamp.replace(':', '-').replace('.', '-')}"
        
        print(f"开始合并 {len(video_urls)} 个视频", file=sys.stderr)
        print(f"视频URLs: {video_urls}", file=sys.stderr)
        
        if not video_urls:
            return jsonify({
                "status": "error",
                "message": "没有提供视频URL"
            }), 400
        
        # 创建临时目录
        temp_dir = tempfile.mkdtemp()
        print(f"创建临时目录: {temp_dir}", file=sys.stderr)
        
        # 下载所有视频文件
        video_files = []
        for i, url in enumerate(video_urls):
            if not url:
                continue
                
            video_file = os.path.join(temp_dir, f'scene_{i+1}.mp4')
            
            try:
                print(f"下载视频 {i+1}/{len(video_urls)}: {url}", file=sys.stderr)
                # 下载视频文件
                urllib.request.urlretrieve(url, video_file)
                video_files.append(video_file)
                print(f"成功下载: {video_file}", file=sys.stderr)
            except Exception as e:
                print(f"下载视频失败 {url}: {e}", file=sys.stderr)
                continue
        
        if not video_files:
            # 清理临时文件
            shutil.rmtree(temp_dir, ignore_errors=True)
            return jsonify({
                "status": "error",
                "message": "没有成功下载任何视频文件"
            }), 400
        
        # 使用ffmpeg合并视频
        output_file = os.path.join(OUTPUT_DIR, f'{output_filename}.mp4')
        
        # 创建文件列表
        filelist_path = os.path.join(temp_dir, 'filelist.txt')
        with open(filelist_path, 'w') as f:
            for video_file in video_files:
                f.write(f"file '{video_file}'\n")
        
        print(f"创建文件列表: {filelist_path}", file=sys.stderr)
        
        # 执行ffmpeg合并命令
        ffmpeg_cmd = [
            'ffmpeg', '-y',  # -y 覆盖输出文件
            '-f', 'concat',
            '-safe', '0',
            '-i', filelist_path,
            '-c', 'copy',  # 复制流，不重新编码
            output_file
        ]
        
        print(f"执行ffmpeg命令: {' '.join(ffmpeg_cmd)}", file=sys.stderr)
        
        result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            # 获取文件信息
            file_size = os.path.getsize(output_file) if os.path.exists(output_file) else 0
            
            # 计算总时长（假设每个视频8秒）
            total_duration = len(video_files) * 8
            
            # 清理临时文件
            shutil.rmtree(temp_dir, ignore_errors=True)
            
            print(f"视频合并成功: {output_file}", file=sys.stderr)
            
            return jsonify({
                "status": "success",
                "final_video_url": get_output_file_url(f"{output_filename}.mp4"),
                "filename": f"{output_filename}.mp4",
                "total_duration": total_duration,
                "file_size": f"{file_size / (1024*1024):.2f} MB",
                "merged_scenes": len(video_files),
                "story_title": story_title,
                "timestamp": timestamp,
                "task_ids": task_ids,
                "total_scenes": total_scenes
            })
        else:
            print(f"ffmpeg错误: {result.stderr}", file=sys.stderr)
            # 清理临时文件
            shutil.rmtree(temp_dir, ignore_errors=True)
            
            return jsonify({
                "status": "error",
                "message": f"视频合并失败: {result.stderr}"
            }), 500
            
    except Exception as e:
        print(f"视频合并异常: {e}", file=sys.stderr)
        return jsonify({
            "status": "error",
            "message": f"视频合并异常: {str(e)}"
        }), 500

@app.route('/output/<filename>')
def serve_output_file(filename):
    """提供输出文件的访问"""
    try:
        file_path = os.path.join(OUTPUT_DIR, filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({"error": "文件不存在"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/image/generate', methods=['POST'])
def generate_image():
    """
    图像生成API - 支持并行处理
    接收场景数组，返回任务ID
    """
    try:
        data = request.get_json()
        scenes = data.get('scenes', [])
        task_id = data.get('task_id', f"img_{int(time.time())}_{uuid.uuid4().hex[:8]}")
        callback_url = data.get('callback_url')
        
        if not scenes:
            return jsonify({
                "status": "error",
                "message": "scenes 参数为空"
            }), 400
        
        # 加载图像工作流
        image_workflow_path = os.getenv("IMAGE_WORKFLOW_PATH", "/app/workflowv2/flux_dev_full_text_to_image.json")
        
        try:
            with open(image_workflow_path, 'r', encoding='utf-8') as f:
                base_workflow = json.load(f)
        except Exception as e:
            return jsonify({
                "status": "error",
                "message": f"加载工作流失败: {str(e)}"
            }), 500
        
        # 从环境变量读取 ComfyUI 节点池
        from src.utils.load_balancer import get_image_load_balancer
        
        try:
            load_balancer = get_image_load_balancer()
        except Exception as e:
            return jsonify({
                "status": "error",
                "message": f"初始化负载均衡器失败: {str(e)}"
            }), 500
        
        # 为每个场景分配节点并提交任务
        results = []
        for scene in scenes:
            scene_id = scene.get('id') or scene.get('scene_id', 0)
            scene_index = scene.get('scene_index', 0)
            image_prompt = scene.get('imagePrompt', '')
            
            if not image_prompt:
                results.append({
                    "scene_id": scene_id,
                    "scene_index": scene_index,
                    "status": "error",
                    "error": "imagePrompt 为空"
                })
                continue
            
            # 选择 ComfyUI 节点（轮询）
            comfyui_url = load_balancer.get_node(scene_index)
            
            # 更新工作流中的提示词
            workflow = json.loads(json.dumps(base_workflow))
            # 假设节点41是CLIP文本编码节点
            if '41' in workflow and 'inputs' in workflow['41']:
                workflow['41']['inputs']['clip_l'] = image_prompt
            
            # 提交到 ComfyUI
            try:
                response = requests.post(
                    f"{comfyui_url}/prompt",
                    json={"prompt": workflow},
                    timeout=30
                )
                
                if response.status_code == 200:
                    prompt_id = response.json().get('prompt_id')
                    results.append({
                        "scene_id": scene_id,
                        "scene_index": scene_index,
                        "status": "processing",
                        "prompt_id": prompt_id,
                        "comfyui_url": comfyui_url
                    })
                else:
                    results.append({
                        "scene_id": scene_id,
                        "scene_index": scene_index,
                        "status": "error",
                        "error": f"提交失败: {response.status_code}"
                    })
            except Exception as e:
                results.append({
                    "scene_id": scene_id,
                    "scene_index": scene_index,
                    "status": "error",
                    "error": str(e)
                })
        
        return jsonify({
            "status": "processing",
            "task_id": task_id,
            "scenes": results,
            "message": f"已提交 {len(results)} 个图像生成任务"
        })
        
    except Exception as e:
        print(f"图像生成异常: {e}", file=sys.stderr)
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/image/status', methods=['POST'])
def check_image_status():
    """检查图像生成状态"""
    try:
        data = request.get_json()
        prompt_id = data.get('prompt_id')
        comfyui_url = data.get('comfyui_url', COMFYUI_URL)
        
        if not prompt_id:
            return jsonify({
                "status": "error",
                "message": "prompt_id 参数缺失"
            }), 400
        
        # 查询 ComfyUI 状态
        response = requests.get(f"{comfyui_url}/history/{prompt_id}", timeout=10)
        
        if response.status_code != 200:
            return jsonify({
                "status": "error",
                "message": f"查询失败: {response.status_code}"
            }), response.status_code
        
        history = response.json()
        
        if prompt_id not in history:
            return jsonify({
                "status": "processing",
                "message": "任务处理中"
            })
        
        task_info = history[prompt_id]
        
        # 检查是否完成
        if task_info.get('status', {}).get('completed', False):
            # 提取图像文件名
            outputs = task_info.get('outputs', {})
            image_url = None
            
            for node_id, node_output in outputs.items():
                if 'images' in node_output and node_output['images']:
                    filename = node_output['images'][0].get('filename')
                    if filename:
                        image_url = f"{PUBLIC_API_BASE_URL}/output/{filename}"
                        break
            
            return jsonify({
                "status": "completed",
                "imageUrl": image_url,
                "prompt_id": prompt_id
            })
        else:
            return jsonify({
                "status": "processing",
                "message": "任务处理中"
            })
            
    except Exception as e:
        print(f"检查图像状态异常: {e}", file=sys.stderr)
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    print("🚀 启动ComfyUI API服务器", file=sys.stderr)
    print(f"📋 ComfyUI地址: {COMFYUI_URL}", file=sys.stderr)
    print(f"📋 音频工作流: {AUDIO_WORKFLOW_PATH}", file=sys.stderr)
    print(f"📋 视频工作流: {VIDEO_WORKFLOW_PATH}", file=sys.stderr)
    print(f"📋 输出目录: {OUTPUT_DIR}", file=sys.stderr)
    app.run(host='0.0.0.0', port=8001, debug=True)
