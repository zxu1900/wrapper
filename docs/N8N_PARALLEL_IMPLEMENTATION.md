# n8n 并行处理实施指南

## 📋 已完成

### 1. ✅ 环境变量配置

已在 `docker-compose.yml` 中添加：
```yaml
# n8n 服务
- COMFYUI_IMAGE_NODES=${COMFYUI_IMAGE_NODES:-http://117.50.175.32:8188}
- COMFYUI_VIDEO_NODES=${COMFYUI_VIDEO_NODES:-http://117.50.175.32:8188}

# comfyui_api 服务
- IMAGE_WORKFLOW_PATH=/app/workflowv2/flux_dev_full_text_to_image.json
```

### 2. ✅ 负载均衡器

已创建 `src/utils/load_balancer.py`：
- 支持轮询（Round Robin）和随机（Random）策略
- 从环境变量读取节点池配置
- 提供单例模式的全局访问接口

### 3. ✅ 图像生成 API

已在 `src/comfyui/api_server.py` 中添加：
- `POST /api/image/generate` - 提交图像生成任务
- `POST /api/image/status` - 查询图像生成状态

##  🚀 使用方法

### 配置多台 ComfyUI 机器

编辑 `.env` 文件：
```bash
# 图像生成节点池（逗号分隔）
COMFYUI_IMAGE_NODES=http://192.168.1.101:8188,http://192.168.1.102:8188,http://192.168.1.103:8188

# 视频生成节点池
COMFYUI_VIDEO_NODES=http://192.168.1.104:8188,http://192.168.1.105:8188
```

### 重启服务

```bash
cd /root/app/n8n_video
docker compose stop n8n comfyui_api
docker compose up -d n8n comfyui_api
```

## 📝 n8n Workflow 创建指南

### 图像生成 Workflow (story_images_parallel)

#### 节点结构

1. **Webhook 接收** (`/webhook/story_images_parallel`)
   ```json
   {
     "scenes": [
       {"id": 1, "imagePrompt": "...", "scene_index": 0},
       {"id": 2, "imagePrompt": "...", "scene_index": 1}
     ],
     "task_id": "img_xxx",
     "callback_url": "https://backend.com/api/ai/image-callback/img_xxx"
   }
   ```

2. **Code 节点 - 验证输入**
   ```python
   scenes = $json.get('scenes', [])
   task_id = $json.get('task_id', '')
   callback_url = $json.get('callback_url', '')
   
   if not scenes:
       raise Exception('scenes 参数缺失')
   if not callback_url:
       raise Exception('callback_url 参数缺失')
   
   return {
       'scenes': scenes,
       'task_id': task_id,
       'callback_url': callback_url,
       'total_scenes': len(scenes)
   }
   ```

3. **Code 节点 - 分配 ComfyUI 节点**
   ```python
   import os
   
   # 读取节点池
   nodes_str = os.environ.get('COMFYUI_IMAGE_NODES', '')
   nodes = [n.strip() for n in nodes_str.split(',') if n.strip()]
   
   if not nodes:
       raise Exception('COMFYUI_IMAGE_NODES 未配置')
   
   scenes = $json.get('scenes', [])
   scenes_with_nodes = []
   
   for scene in scenes:
       scene_index = scene.get('scene_index', 0)
       comfyui_url = nodes[scene_index % len(nodes)]
       
       scenes_with_nodes.append({
           **scene,
           'comfyui_url': comfyui_url
       })
   
   return scenes_with_nodes
   ```

4. **Split In Batches** 
   - `batchSize`: 设置为 ComfyUI 机器数量（例如 2 或 3）
   - 实现并行处理

5. **HTTP Request - 提交图像生成**
   ```json
   {
     "method": "POST",
     "url": "http://comfyui_api:8001/api/image/generate",
     "body": {
       "scenes": [{{ $json }}],
       "task_id": "{{ $('Code').item.json.task_id }}"
     },
     "options": {
       "timeout": 30000,
       "continueOnFail": true,
       "maxTries": 3
     }
   }
   ```

6. **Loop - 轮询状态** (使用 Wait + HTTP Request)
   ```json
   {
     "method": "POST",
     "url": "http://comfyui_api:8001/api/image/status",
     "body": {
       "prompt_id": "{{ $json.prompt_id }}",
       "comfyui_url": "{{ $json.comfyui_url }}"
     }
   }
   ```

7. **Code 节点 - 汇总结果**
   ```python
   from datetime import datetime
   
   all_results = items
   
   images = []
   completed = 0
   failed = 0
   
   for item in all_results:
       data = item['json']
       if data.get('status') == 'completed':
           images.append({
               'scene_id': data.get('scene_id'),
               'scene_index': data.get('scene_index'),
               'imageUrl': data.get('imageUrl')
           })
           completed += 1
       else:
           images.append({
               'scene_id': data.get('scene_id'),
               'scene_index': data.get('scene_index'),
               'imageUrl': None,
               'error': data.get('error', 'Unknown error')
           })
           failed += 1
   
   # 按 scene_index 排序
   images.sort(key=lambda x: x.get('scene_index', 0))
   
   status = 'completed' if failed == 0 else ('completed_with_errors' if completed > 0 else 'failed')
   
   return {
       'status': status,
       'task_id': $('Code').item.json.task_id,
       'images': images,
       'stats': {
           'total_scenes': len(all_results),
           'completed_scenes': completed,
           'failed_scenes': failed,
           'total_time_seconds': 0  # 可以计算实际时间
       }
   }
   ```

8. **HTTP Request - 回调后端**
   ```json
   {
     "method": "POST",
     "url": "{{ $('Webhook').item.json.body.callback_url }}",
     "body": "={{ $json }}"
   }
   ```

## 🧪 测试

### 1. 测试图像生成 API

```bash
curl -X POST http://localhost:8001/api/image/generate \
  -H "Content-Type: application/json" \
  -d '{
    "scenes": [
      {
        "id": 1,
        "scene_index": 0,
        "imagePrompt": "A cute cartoon rabbit in the forest"
      },
      {
        "id": 2,
        "scene_index": 1,
        "imagePrompt": "A wise old owl on the tree"
      }
    ],
    "task_id": "test_img_001"
  }'
```

### 2. 检查负载均衡

```bash
# 进入容器
docker exec -it comfyui_api python -c "
from src.utils.load_balancer import get_image_load_balancer
lb = get_image_load_balancer()
print(f'Nodes: {lb.get_all_nodes()}')
print(f'Count: {lb.get_node_count()}')
for i in range(5):
    print(f'Request {i}: {lb.get_node(i)}')
"
```

### 3. 验证环境变量

```bash
docker exec comfyui_api env | grep COMFYUI
```

## 📊 性能对比

### 串行处理（当前）
- 6 张图片 × 3 秒 = 18 秒

### 并行处理（2 台机器）
- 6 张图片 ÷ 2 台 × 3 秒 = 9 秒（提速 50%）

### 并行处理（3 台机器）
- 6 张图片 ÷ 3 台 × 3 秒 = 6 秒（提速 67%）

## 🚨 注意事项

1. **环境变量格式**
   - 必须用逗号分隔，不要有额外空格
   - 正确：`http://192.168.1.101:8188,http://192.168.1.102:8188`
   - 错误：`http://192.168.1.101:8188, http://192.168.1.102:8188` (逗号后有空格)

2. **并行度设置**
   - `batchSize` 不要超过 ComfyUI 机器数量
   - 图像生成：可以设置为机器数（GPU 占用低）
   - 视频生成：建议 1:1（GPU 占用高）

3. **错误处理**
   - 单个场景失败不影响其他场景
   - 最多重试 3 次
   - 部分成功也会回调（status: completed_with_errors）

4. **超时设置**
   - 图像生成：30 秒（单张）
   - 视频生成：15 分钟（单段）
   - 整体任务：根据场景数和并行度调整

## 📚 下一步

1. 在 n8n 界面中创建 `story_images_parallel` workflow
2. 导入上述节点配置
3. 测试单场景和多场景
4. 监控日志和性能
5. 根据实际情况调整并行度和超时设置

## 🔗 相关文档

- [需求文档](./N8N_PARALLEL_REQUIREMENTS.md)
- [负载均衡器代码](../src/utils/load_balancer.py)
- [API Server 代码](../src/comfyui/api_server.py)


