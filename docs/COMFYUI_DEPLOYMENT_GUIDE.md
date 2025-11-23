# ComfyUI部署指南

## 🎯 项目概述

我们已经成功将n8n工作流从SiliconFlow API切换到自己的ComfyUI服务，实现了成本优化和自主控制。

## 🏗️ 架构说明

### 服务架构
```
n8n工作流 → ComfyUI API服务 → ComfyUI服务 → GPU服务器
    ↓              ↓              ↓
  表单输入       REST API      工作流执行
    ↓              ↓              ↓
  场景分析      任务管理        音频/视频生成
    ↓              ↓              ↓
  并行处理      状态检查        文件输出
    ↓              ↓              ↓
  融合处理      结果收集        本地存储
```

### 服务地址
- **ComfyUI服务**: http://117.50.205.80:8188/
- **ComfyUI API服务**: http://117.50.205.80:8000/
- **n8n工作流**: http://localhost:5678/home/workflows

## 📁 文件结构

### 核心文件
```
n8n/
├── comfyui/
│   ├── audio_workflow.json          # 音频生成工作流
│   └── video_wan2_2_14B_t2v.json   # 视频生成工作流
├── comfyui_api_server.py            # ComfyUI API服务
├── test_comfyui_api.py             # API测试脚本
├── start_comfyui_api.sh            # 启动脚本
├── n8n_workflow_comfyui.json       # 新的n8n工作流
└── COMFYUI_DEPLOYMENT_GUIDE.md     # 部署指南
```

## 🚀 部署步骤

### 1. 启动ComfyUI API服务

```bash
# 方法1：使用启动脚本
./start_comfyui_api.sh

# 方法2：直接运行
python3 comfyui_api_server.py
```

### 2. 测试API服务

```bash
# 运行测试脚本
python3 test_comfyui_api.py
```

### 3. 导入n8n工作流

1. 打开n8n: http://localhost:5678/home/workflows
2. 点击"Import from file"
3. 选择 `n8n_workflow_comfyui.json`
4. 保存并激活工作流

### 4. 启动融合服务

```bash
# 启动本地融合API服务
python3 fusion_api_server.py
```

## 🔧 API接口说明

### ComfyUI API服务接口

#### 1. 音频生成
```http
POST http://117.50.205.80:8000/api/audio/speech
Content-Type: application/json

{
  "input": "小马想过河去城里玩，碰到了一条大河，他不知道深浅，在河边很迷茫。"
}
```

**响应**:
```json
{
  "task_id": "uuid-string",
  "status": "processing",
  "message": "音频生成任务已提交"
}
```

#### 2. 视频生成
```http
POST http://117.50.205.80:8000/api/video/submit
Content-Type: application/json

{
  "prompt": "[Little horse and wide river] + [A confused little horse stands by a riverbank, looking at the deep water with hesitation, cartoon style, bright colors, children's animation style]"
}
```

**响应**:
```json
{
  "requestId": "uuid-string",
  "status": "processing",
  "message": "视频生成任务已提交"
}
```

#### 3. 视频状态检查
```http
POST http://117.50.205.80:8000/api/video/status
Content-Type: application/json

{
  "requestId": "uuid-string"
}
```

**响应**:
```json
{
  "requestId": "uuid-string",
  "status": "success",
  "message": "视频生成完成",
  "results": {
    "videos": [{
      "url": "http://117.50.205.80:8188/view?filename=video.mp4",
      "filename": "video.mp4"
    }]
  }
}
```

## 🎬 工作流说明

### n8n工作流流程

1. **故事输入表单** - 用户输入故事内容
2. **场景分析** - 使用DeepSeek分析故事，生成分镜数据
3. **解析场景数据** - 解析JSON格式的分镜数据
4. **分镜循环处理** - 使用Split In Batches处理每个分镜
5. **并行生成**:
   - **生成音频** - 调用ComfyUI API生成语音
   - **提交视频生成** - 调用ComfyUI API生成视频
6. **等待完成** - 检查视频生成状态，等待完成
7. **融合处理** - 将音频、视频、字幕融合
8. **合并所有分镜** - 将所有分镜合并为最终视频

### 关键特性

- ✅ **并行处理** - 音频和视频同时生成
- ✅ **状态监控** - 实时检查生成状态
- ✅ **错误处理** - 完善的错误处理和重试机制
- ✅ **成本优化** - 使用自己的GPU服务器
- ✅ **自主控制** - 完全控制生成过程

## 🔍 调试指南

### 1. 检查服务状态

```bash
# 检查ComfyUI服务
curl http://117.50.205.80:8188/

# 检查ComfyUI API服务
curl http://117.50.205.80:8000/api/status
```

### 2. 查看日志

```bash
# 查看API服务日志
tail -f comfyui_api_server.log

# 查看n8n日志
docker logs n8n-container-id
```

### 3. 测试单个接口

```bash
# 测试音频生成
python3 -c "
import requests
response = requests.post('http://117.50.205.80:8000/api/audio/speech', 
                        json={'input': '测试文本'})
print(response.json())
"
```

## 📊 性能优化

### 1. GPU资源管理
- RTX 3090 24GB显存足够处理视频生成
- 可以同时处理多个任务
- 注意显存使用情况

### 2. 网络优化
- 使用内网IP减少延迟
- 设置合适的超时时间
- 启用连接池

### 3. 存储优化
- 定期清理临时文件
- 使用SSD存储提高IO性能
- 设置文件压缩

## 🛠️ 故障排除

### 常见问题

#### 1. ComfyUI服务不可用
```bash
# 检查服务状态
ssh -p 23 root@117.50.205.80
ps aux | grep comfyui
```

#### 2. API服务连接失败
```bash
# 检查端口是否开放
telnet 117.50.205.80 8000
```

#### 3. 工作流执行失败
- 检查n8n日志
- 验证API密钥
- 检查网络连接

#### 4. 视频生成超时
- 增加超时时间
- 检查GPU状态
- 优化工作流参数

## 📈 监控指标

### 关键指标
- **任务成功率** - 生成任务的成功率
- **平均处理时间** - 音频/视频生成时间
- **GPU使用率** - GPU资源利用率
- **API响应时间** - 接口响应速度

### 监控工具
- **n8n执行日志** - 工作流执行状态
- **ComfyUI日志** - 生成任务状态
- **系统监控** - GPU/CPU/内存使用情况

## 🎉 成功标准

### 功能要求
- ✅ 音频生成功能正常
- ✅ 视频生成功能正常
- ✅ 融合功能正常
- ✅ 工作流自动化正常

### 性能要求
- ✅ 音频生成时间 < 30秒
- ✅ 视频生成时间 < 5分钟
- ✅ 融合处理时间 < 1分钟
- ✅ 整体流程时间 < 10分钟

### 成本要求
- ✅ 使用自己的GPU服务器
- ✅ 避免SiliconFlow API费用
- ✅ 按需启动和停止服务

---

**部署完成时间**: 2025-09-04
**服务状态**: 已部署并测试
**下一步**: 生产环境优化和监控


