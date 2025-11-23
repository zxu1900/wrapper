# n8n Workflows

## 📋 Workflow 文件说明

### 1. 图像生成 Workflow
- **文件**: `story_images_parallel.json`
- **Webhook 路径**: `/webhook/story_images_parallel`
- **功能**: 并行图像生成，支持多台 ComfyUI 机器负载均衡

### 2. 视频生成 Workflow（升级版）
- **文件**: `story_final_v3_parallel.json`
- **Webhook 路径**: `/webhook/story_final_v2` (兼容现有后端)
- **功能**: 并行视频生成，支持多台 ComfyUI 机器负载均衡

## 🚀 快速导入

### 在 n8n 中导入

1. **登录 n8n**
   ```
   http://49.235.210.6:5678
   ```

2. **导入 Workflow**
   - 点击左上角 "+" → "Import from File"
   - 选择对应的 JSON 文件
   - 点击 "Import"

3. **配置环境变量**
   - 在 n8n 中设置 Variables：
     - `COMFYUI_IMAGE_NODES` - 图像生成节点池
     - `COMFYUI_VIDEO_NODES` - 视频生成节点池
   - 或通过 Docker 环境变量配置（已配置）

4. **激活 Workflow**
   - 点击右上角 "Active" 开关

## ⚙️ 配置说明

### 并行度设置

#### 图像生成 Workflow
- **节点**: "Split In Batches (并行)"
- **batchSize**: 建议设置为 ComfyUI 机器数量
- **示例**: 2 台机器 → `batchSize = 2`

#### 视频生成 Workflow
- **节点**: "Split In Batches (并行)"
- **batchSize**: 建议设置为 1-2（GPU 占用高）
- **示例**: 2 台机器 → `batchSize = 2`

### 环境变量

在 `.env` 文件中配置：

```bash
# 图像生成节点池（逗号分隔）
COMFYUI_IMAGE_NODES=http://192.168.1.101:8188,http://192.168.1.102:8188

# 视频生成节点池
COMFYUI_VIDEO_NODES=http://192.168.1.103:8188,http://192.168.1.104:8188
```

## 📊 性能提升

### 图像生成
- **串行**：6 张图片 × 3 秒 = 18 秒
- **并行（2台）**：6 张图片 ÷ 2 × 3 秒 = 9 秒（提速 50%）

### 视频生成
- **串行**：6 场景 × 8 分钟 = 48 分钟
- **并行（2台）**：6 场景 ÷ 2 × 8 分钟 = 24 分钟（提速 50%）

## 📚 详细文档

- [导入指南](../docs/WORKFLOW_IMPORT_GUIDE.md)
- [并行处理需求](../docs/N8N_PARALLEL_REQUIREMENTS.md)
- [实施指南](../docs/N8N_PARALLEL_IMPLEMENTATION.md)

