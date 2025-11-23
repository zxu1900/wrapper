# GPU服务器ComfyUI开发上下文

## 🎯 项目背景

我们正在开发一个**故事转视频**的完整系统，现在需要部署自己的GPU服务器来降低视频生成成本，替代SiliconFlow API调用。

## 🖥️ GPU服务器信息

### 服务器配置
- **Host ID**: uhost-1gfp4635b8gf
- **GPU**: RTX 3090 × 1 (24GB显存)
- **镜像**: ComfyUI_v0.3.50
- **系统盘**: 200GB
- **公网IP**: 117.50.205.80
- **内网IP**: 10.60.182.96
- **SSH端口**: 23

### SSH连接信息
```bash
ssh -p 23 root@117.50.205.80
密码: 2Rgz94xs65038aqX
```

## 🎬 开发目标

### 主要任务
1. **文字转语音(TTS)** - 使用ComfyUI生成语音
2. **文字转视频(T2V)** - 使用ComfyUI生成视频
3. **创建API接口** - 供n8n工作流调用
4. **集成到现有系统** - 替换SiliconFlow API

### 技术栈
- **ComfyUI** - 节点式AI工具
- **Stable Video Diffusion** - 视频生成模型
- **TTS模型** - 语音合成
- **Flask/FastAPI** - REST API服务
- **n8n集成** - 工作流自动化

## 📋 当前项目状态

### ✅ 已完成
- n8n工作流基础架构
- SiliconFlow API集成（音频和视频）
- 音频、视频、字幕融合功能
- 并行执行测试框架

### 🔧 当前问题
- SiliconFlow API成本高（约2元/视频）
- 需要部署自己的GPU服务
- 需要开发ComfyUI工作流

### 🎯 下一步任务
1. **连接GPU服务器** - SSH登录并检查环境
2. **配置ComfyUI** - 安装和配置视频生成模型
3. **开发TTS工作流** - 文字转语音功能
4. **开发T2V工作流** - 文字转视频功能
5. **创建API服务** - 提供REST接口
6. **集成到n8n** - 修改现有工作流

## 🔧 开发计划

### 阶段1：环境搭建
```bash
# 1. 连接服务器
ssh -p 23 root@117.50.205.80

# 2. 检查GPU状态
nvidia-smi

# 3. 检查ComfyUI安装
ls -la /workspace/comfyui

# 4. 启动ComfyUI
cd /workspace/comfyui
python main.py
```

### 阶段2：模型安装
```bash
# 1. 安装Stable Video Diffusion
# 2. 安装TTS模型
# 3. 配置工作流
# 4. 测试功能
```

### 阶段3：API开发
```python
# 创建Flask API服务
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.route('/api/video/generate', methods=['POST'])
def generate_video():
    # 调用ComfyUI生成视频
    pass

@app.route('/api/audio/generate', methods=['POST'])
def generate_audio():
    # 调用ComfyUI生成语音
    pass
```

### 阶段4：n8n集成
```json
{
  "parameters": {
    "method": "POST",
    "url": "http://117.50.205.80:8000/api/video/generate",
    "jsonBody": "{\n  \"prompt\": \"{{ $json.video_prompt }}\",\n  \"duration\": 6\n}"
  }
}
```

## 📁 重要文件

### 现有项目文件
- `n8n_workflow_simple_merge.json` - 当前n8n工作流
- `test_siliconflow_api.py` - API测试脚本
- `fusion_api_server.py` - 融合API服务器

### 需要创建的文件
- `comfyui_video_workflow.json` - ComfyUI视频生成工作流
- `comfyui_audio_workflow.json` - ComfyUI语音生成工作流
- `gpu_api_server.py` - GPU服务器API
- `n8n_workflow_gpu.json` - 使用GPU的n8n工作流

## 🔑 API密钥信息

### 当前使用的API（请通过环境变量设置）
- **SiliconFlow**: 请设置 `SILI_FLOW_API_KEY` 环境变量
- **DeepSeek**: 请设置 `DEEPSEEK_API_KEY` 环境变量
- **n8n**: 请设置 `N8N_API_KEY` 环境变量

### 目标
- 用GPU服务器API替换SiliconFlow API
- 保持相同的接口格式以便无缝切换

## 🚀 快速开始命令

### 连接服务器
```bash
ssh -p 23 root@117.50.205.80
# 密码: 2Rgz94xs65038aqX
```

### 检查环境
```bash
# 检查GPU
nvidia-smi

# 检查ComfyUI
ls -la /workspace/comfyui
cd /workspace/comfyui
python main.py --help
```

### 启动服务
```bash
# 启动ComfyUI
cd /workspace/comfyui
python main.py --listen 0.0.0.0 --port 8188

# 启动API服务
python gpu_api_server.py
```

## 📝 开发注意事项

### 1. 成本控制
- GPU实例按小时计费（约¥1.50/小时）
- 使用完成后及时关机
- 设置定时关机避免浪费

### 2. 性能优化
- RTX 3090 24GB显存足够视频生成
- 可以同时处理多个任务
- 注意显存使用情况

### 3. 网络配置
- 公网IP: 117.50.205.80
- 需要开放API端口（如8000）
- 确保防火墙配置正确

### 4. 数据安全
- 定期备份重要文件
- 注意API密钥安全
- 监控服务器状态

## 🎯 成功标准

### 功能要求
1. **TTS功能** - 输入文字，输出MP3音频
2. **T2V功能** - 输入文字，输出MP4视频
3. **API接口** - RESTful API供n8n调用
4. **性能要求** - 视频生成时间<2分钟

### 集成要求
1. **无缝替换** - 与SiliconFlow API接口兼容
2. **错误处理** - 完善的错误处理和重试机制
3. **监控日志** - 详细的执行日志和状态监控

## 📞 联系信息

如有问题，请检查：
1. GPU服务器状态和网络连接
2. ComfyUI模型安装和配置
3. API服务运行状态
4. n8n工作流集成

---

**创建时间**: 2025-09-04
**项目状态**: GPU服务器部署阶段
**下一步**: 连接服务器并开始ComfyUI开发


