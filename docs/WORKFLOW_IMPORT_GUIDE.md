# n8n Workflow 导入指南

## 📋 概述

本文档说明如何导入和配置两个新的 workflow：
1. **图像生成 workflow** (`story_images_parallel.json`)
2. **升级后的视频生成 workflow** (`story_final_v3_parallel.json`)

---

## 🖼️ 图像生成 Workflow

### 文件位置
`workflows/story_images_parallel.json`

### 导入步骤

1. **登录 n8n**
   - 访问：http://49.235.210.6:5678

2. **导入 Workflow**
   - 点击左上角 "+" → "Import from File"
   - 选择 `workflows/story_images_parallel.json`
   - 点击 "Import"

3. **配置 Webhook**
   - Workflow 中有一个 "Webhook 接收" 节点
   - Webhook 路径：`/webhook/story_images_parallel`
   - 保存后会显示完整的 webhook URL

4. **配置环境变量（在 n8n 中）**
   - 点击右上角设置图标 → "Variables"
   - 添加变量：
     - 名称：`COMFYUI_IMAGE_NODES`
     - 值：`http://117.50.175.32:8188`（或逗号分隔多个节点）
   - 保存

5. **配置 Split In Batches**
   - 找到 "Split In Batches (并行)" 节点
   - 设置 `batchSize` 为 ComfyUI 机器数量（例如：2 或 3）
   - 或使用表达式：`{{ Math.max(1, (process.env.COMFYUI_IMAGE_NODES || '').split(',').filter(n => n.trim()).length) }}`

6. **激活 Workflow**
   - 点击右上角 "Active" 开关
   - Workflow 激活后，webhook 才可用

### 测试

```bash
curl -X POST http://49.235.210.6:5678/webhook/story_images_parallel \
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
    "task_id": "test_img_001",
    "callback_url": "http://your-backend.com/api/ai/image-callback/test_img_001"
  }'
```

---

## 🎬 视频生成 Workflow 升级

### 文件位置
`workflows/story_final_v3_parallel.json`

### 导入步骤

1. **备份现有 Workflow**（如果已存在 `story_final_v2`）
   - 在 n8n 中导出现有 workflow
   - 保存为备份文件

2. **导入新 Workflow**
   - 点击 "+" → "Import from File"
   - 选择 `workflows/story_final_v3_parallel.json`
   - 点击 "Import"

3. **重命名或替换**
   - 如果已存在 `story_final_v2`，可以选择：
     - **选项 A**：重命名新 workflow 为 `story_final_v3_parallel`
     - **选项 B**：删除旧的 `story_final_v2`，将新 workflow 的 webhook 路径改为 `story_final_v2`

4. **配置环境变量**
   - 在 n8n Variables 中添加：
     - 名称：`COMFYUI_VIDEO_NODES`
     - 值：`http://117.50.175.32:8188`（或逗号分隔多个节点）

5. **配置并行度**
   - 找到 "Split In Batches (并行)" 节点
   - 设置 `batchSize` 为机器数量
   - 建议值：
     - 2 台机器 → `batchSize = 2`
     - 3 台机器 → `batchSize = 3`
     - ⚠️ 注意：视频生成 GPU 占用高，不建议超过机器数量

6. **更新后端配置**（如果需要）
   - 如果修改了 webhook 路径，需要更新 `docker-compose.yml` 中的 `N8N_STORY_WEBHOOK_URL`
   - 或者保持 webhook 路径为 `story_final_v2`（向后兼容）

7. **激活 Workflow**

### 主要改进

相比旧版本（串行）：
- ✅ **并行处理**：多个场景同时生成
- ✅ **负载均衡**：自动分配到不同 ComfyUI 机器
- ✅ **统计信息**：增加完成时间和成功率统计

### 性能提升

- **旧版本（串行）**：6 场景 × 8 分钟 = 48 分钟
- **新版本（2 台机器并行）**：6 场景 ÷ 2 × 8 分钟 = 24 分钟（提速 50%）

---

## ⚙️ 配置说明

### 环境变量设置

在 n8n 中设置环境变量的两种方式：

#### 方式 1：n8n Variables（推荐）

1. 点击右上角设置图标 → "Variables"
2. 点击 "Add Variable"
3. 添加：
   - **名称**：`COMFYUI_IMAGE_NODES`
   - **值**：`http://192.168.1.101:8188,http://192.168.1.102:8188`
   - **类型**：String
4. 保存

#### 方式 2：Docker 环境变量

在 `docker-compose.yml` 中设置（已配置）：
```yaml
environment:
  - COMFYUI_IMAGE_NODES=${COMFYUI_IMAGE_NODES:-http://117.50.175.32:8188}
  - COMFYUI_VIDEO_NODES=${COMFYUI_VIDEO_NODES:-http://117.50.175.32:8188}
```

### 并行度配置

#### 图像生成

- **batchSize 建议值**：ComfyUI 机器数量
- **示例**：
  - 2 台机器 → `batchSize = 2`
  - 3 台机器 → `batchSize = 3`

#### 视频生成

- **batchSize 建议值**：1-2（GPU 占用高）
- **示例**：
  - 2 台机器 → `batchSize = 2`（每台机器同时处理 1 个场景）
  - 4 台机器 → `batchSize = 2`（保守，避免 GPU 过载）

---

## 🔧 故障排除

### 问题 1：环境变量读取失败

**症状**：workflow 报错 "COMFYUI_IMAGE_NODES 环境变量未设置"

**解决方案**：
1. 检查 n8n Variables 中是否正确设置
2. 或使用表达式直接读取 Docker 环境变量
3. 重启 n8n 容器以加载新环境变量

### 问题 2：并行度设置不当

**症状**：部分场景失败或超时

**解决方案**：
1. 降低 `batchSize` 值
2. 检查 ComfyUI 机器负载
3. 调整超时设置

### 问题 3：负载均衡不工作

**症状**：所有任务都分配到同一台机器

**解决方案**：
1. 检查环境变量格式（逗号分隔，无空格）
2. 验证节点 URL 是否正确
3. 检查 Code 节点中的负载均衡逻辑

---

## 📊 监控和调试

### 查看 Workflow 执行

1. 在 n8n 界面中打开 workflow
2. 点击 "Executions" 标签
3. 查看每个节点的输入/输出数据

### 查看日志

```bash
# 查看 n8n 日志
docker logs n8n

# 查看 comfyui_api 日志
docker logs comfyui_api | grep -i "image\|video"
```

### 性能监控

- 记录每个 workflow 的执行时间
- 对比串行和并行的性能差异
- 根据实际情况调整并行度

---

## 🔄 升级路径

### 从旧版本升级

如果已经有 `story_final_v2` workflow：

1. **方案 A：保留旧版本，使用新名称**
   - 导入新 workflow 为 `story_final_v3_parallel`
   - 测试新 workflow
   - 测试通过后，切换后端调用

2. **方案 B：直接替换**
   - 导出旧 workflow 作为备份
   - 删除旧的 `story_final_v2`
   - 导入新 workflow，使用相同的 webhook 路径 `story_final_v2`
   - 这样后端不需要修改

---

## 📝 下一步

1. ✅ 导入 workflow JSON 文件
2. ✅ 配置环境变量
3. ✅ 设置并行度
4. ✅ 测试单个场景
5. ✅ 测试多个场景并行
6. ✅ 监控性能
7. ✅ 根据实际情况优化配置

---

**最后更新**: 2025-11-23  
**Workflow 版本**: v3 (并行处理)

