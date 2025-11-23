# 当前 n8n Workflow 状态

## 📊 概述

当前系统中有两个主要的生成流程：
1. **视频生成 Workflow** - 已实现，串行处理
2. **图像生成 Workflow** - API 已创建，n8n workflow 待创建

---

## 🎬 视频生成 Workflow

### 当前状态：✅ 已实现（串行处理）

#### 配置信息
- **Workflow 名称**: `story_final_from_scenes`
- **Webhook 路径**: `/webhook/story_final_v2`
- **后端 API**: `POST /api/drama/generate-video`
- **触发方式**: 后端通过 webhook 触发 n8n workflow

#### 当前实现流程

```
后端 API (/api/drama/generate-video)
  ↓
触发 n8n Webhook (/webhook/story_final_v2)
  ↓
n8n Workflow (story_final_from_scenes)
  ├─ [Webhook 接收]
  ├─ [解析输入] - 提取 scenes 数据
  ├─ [Split In Batches] (batchSize=1) ← 串行处理
  ├─ [Loop] - 逐个场景处理
  │   ├─ [提交音频生成] → http://comfyui_api:8001/api/audio/speech
  │   ├─ [提交视频生成] → http://comfyui_api:8001/api/video/submit
  │   ├─ [检查音频状态] → http://comfyui_api:8001/api/audio/status
  │   ├─ [检查视频状态] → http://comfyui_api:8001/api/video/status
  │   └─ [等待完成] (轮询)
  ├─ [提交融合任务] → http://fusion_api:8002/api/fusion
  ├─ [合并最终视频] → http://comfyui_api:8001/api/video/merge
  └─ [返回结果]
```

#### 输入格式

```json
{
  "scenes": [
    {
      "scene_id": 1,
      "duration": 6,
      "audio_script": "Once upon a time...",
      "subtitle": "Once upon a time...",
      "video_prompt": "A cute rabbit hopping in the forest"
    }
  ],
  "original_story": "Full story text...",
  "taskId": "video_xxx",
  "task_id": "video_xxx"
}
```

#### 当前问题
- ❌ **串行处理**：`batchSize=1`，逐个场景处理
- ❌ **性能瓶颈**：6 个场景需要约 48 分钟（每个场景约 8 分钟）
- ❌ **不支持多机负载均衡**：只能使用单台 ComfyUI 机器

#### 改进计划（根据需求文档）
- ✅ **并行处理**：改为 `batchSize=2` 或更多
- ✅ **负载均衡**：支持多台 ComfyUI 机器轮询分配
- ✅ **统计信息**：增加完成时间、成功率等统计

---

## 🖼️ 图像生成 Workflow

### 当前状态：🚧 部分实现

#### 配置信息
- **Workflow 名称**: `story_images_parallel` (待创建)
- **Webhook 路径**: `/webhook/story_images_parallel` (待创建)
- **后端 API**: `POST /api/image/generate` ✅ 已实现
- **状态查询 API**: `POST /api/image/status` ✅ 已实现

#### 已实现的后端 API

**1. 图像生成 API** (`POST /api/image/generate`)
```python
# 功能：
# - 接收场景数组
# - 为每个场景分配 ComfyUI 节点（负载均衡）
# - 提交图像生成任务到 ComfyUI
# - 返回任务 ID 和状态

# 输入：
{
  "scenes": [
    {"id": 1, "imagePrompt": "...", "scene_index": 0},
    {"id": 2, "imagePrompt": "...", "scene_index": 1}
  ],
  "task_id": "img_xxx",
  "callback_url": "https://backend.com/api/ai/image-callback/img_xxx"
}

# 输出：
{
  "status": "processing",
  "task_id": "img_xxx",
  "scenes": [
    {
      "scene_id": 1,
      "scene_index": 0,
      "status": "processing",
      "prompt_id": "abc123",
      "comfyui_url": "http://192.168.1.101:8188"
    }
  ]
}
```

**2. 状态查询 API** (`POST /api/image/status`)
```python
# 功能：
# - 查询单个图像生成任务的状态
# - 返回图像 URL 或处理状态

# 输入：
{
  "prompt_id": "abc123",
  "comfyui_url": "http://192.168.1.101:8188"
}

# 输出（完成）：
{
  "status": "completed",
  "imageUrl": "http://49.235.210.6:8001/output/story_scene_123_1.png",
  "prompt_id": "abc123"
}

# 输出（处理中）：
{
  "status": "processing",
  "message": "任务处理中"
}
```

#### 待创建的 n8n Workflow

根据需求文档，需要在 n8n 界面中创建以下 workflow：

```
1. [Webhook 接收] (/webhook/story_images_parallel)
   ↓
2. [解析输入] (Code 节点)
   - 验证 scenes, task_id, callback_url
   ↓
3. [为每个场景分配 ComfyUI 节点] (Code 节点)
   - 从 COMFYUI_IMAGE_NODES 环境变量读取节点池
   - 轮询分配：scene_index % node_count
   ↓
4. [Split In Batches] (batchSize = 机器数量)
   - 实现并行处理
   ↓
5. [调用后端 API 生成图片] (HTTP Request)
   - POST http://comfyui_api:8001/api/image/generate
   - 提交单个场景或批次场景
   ↓
6. [轮询状态] (Loop + HTTP Request + Wait)
   - POST http://comfyui_api:8001/api/image/status
   - 直到 status = completed/failed
   ↓
7. [汇总结果] (Code 节点)
   - 收集所有图像 URL
   - 统计成功/失败数
   - 判断总体状态
   ↓
8. [回调后端] (HTTP Request)
   - POST {callback_url}
   - 发送最终结果
```

#### 输入格式（n8n workflow）

```json
{
  "scenes": [
    {
      "id": 1,
      "imagePrompt": "Children book illustration, a cute rabbit in the forest",
      "scene_index": 0
    },
    {
      "id": 2,
      "imagePrompt": "Children book illustration, a wise old owl on the tree",
      "scene_index": 1
    }
  ],
  "task_id": "img_1732345678_abc123",
  "callback_url": "https://backend.example.com/api/ai/image-callback/img_1732345678_abc123"
}
```

#### 输出格式（回调）

```json
{
  "status": "completed",
  "task_id": "img_1732345678_abc123",
  "images": [
    {
      "scene_id": 1,
      "scene_index": 0,
      "imageUrl": "http://49.235.210.6:8001/output/story_scene_123_1.png"
    },
    {
      "scene_id": 2,
      "scene_index": 1,
      "imageUrl": "http://49.235.210.6:8001/output/story_scene_123_2.png"
    }
  ],
  "stats": {
    "total_scenes": 2,
    "completed_scenes": 2,
    "failed_scenes": 0,
    "total_time_seconds": 6.5
  }
}
```

---

## 🔧 ComfyUI API 调用方式

### 当前后端实现

#### 音频生成 (`/api/audio/speech`)
- **Workflow**: `/app/workflowv2/audio_storyv2.json`
- **ComfyUI API**: `POST {COMFYUI_URL}/prompt`
- **状态查询**: 轮询 `/history/{prompt_id}`

#### 视频生成 (`/api/video/submit`)
- **Workflow**: `/app/workflowv2/video_storyv2.json` 或 `video_storyv3.json`
- **ComfyUI API**: `POST {COMFYUI_URL}/prompt`
- **状态查询**: 轮询 `/history/{prompt_id}`

#### 图像生成 (`/api/image/generate`) ✅ 新增
- **Workflow**: `/app/workflowv2/flux_dev_full_text_to_image.json`
- **ComfyUI API**: `POST {comfyui_url}/prompt` (支持多机负载均衡)
- **状态查询**: 轮询 `{comfyui_url}/history/{prompt_id}`

---

## 🚀 改进计划

### 视频生成 Workflow 升级

**当前**: `story_final_v2` (串行)
**目标**: `story_final_v3` (并行)

**主要变更**:
1. 添加负载均衡节点分配
2. 修改 `Split In Batches` 的 `batchSize` 从 1 改为 2（或更多）
3. 添加统计信息收集
4. 优化错误处理和重试

**预期性能提升**:
- 当前（串行）：6 场景 × 8 分钟 = 48 分钟
- 改进后（2台机器并行）：6 场景 ÷ 2 × 8 分钟 = 24 分钟（提速 50%）

### 图像生成 Workflow 创建

**当前**: 只有后端 API，没有 n8n workflow
**目标**: 创建 `story_images_parallel` workflow

**实施步骤**:
1. ✅ 后端 API 已创建
2. ✅ 负载均衡器已实现
3. ⏳ n8n workflow 需要在 n8n 界面中手动创建（参考 `docs/N8N_PARALLEL_IMPLEMENTATION.md`）

---

## 📝 环境变量配置

### n8n 容器环境变量

```yaml
# 并行处理配置
COMFYUI_IMAGE_NODES=http://117.50.175.32:8188  # 或逗号分隔多个节点
COMFYUI_VIDEO_NODES=http://117.50.175.32:8188  # 或逗号分隔多个节点
```

### comfyui_api 容器环境变量

```yaml
COMFYUI_URL=http://117.50.175.32:8188  # 默认 ComfyUI 地址
IMAGE_WORKFLOW_PATH=/app/workflowv2/flux_dev_full_text_to_image.json
VIDEO_WORKFLOW_PATH=/app/workflowv2/video_storyv2.json
AUDIO_WORKFLOW_PATH=/app/workflowv2/audio_storyv2.json
N8N_STORY_WEBHOOK_URL=http://n8n:5678/webhook/story_final_v2
```

---

## 🔗 相关文档

- [并行处理需求文档](./N8N_PARALLEL_REQUIREMENTS.md)
- [并行处理实施指南](./N8N_PARALLEL_IMPLEMENTATION.md)
- [负载均衡器代码](../src/utils/load_balancer.py)
- [API Server 代码](../src/comfyui/api_server.py)

---

**最后更新**: 2025-11-23
**状态**: 
- ✅ 视频生成 workflow - 已实现（串行）
- 🚧 图像生成 workflow - API 已实现，n8n workflow 待创建

