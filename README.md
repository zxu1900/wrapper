# N8N Story-to-Video Project

一个将故事文本自动转换为包含语音、视频和字幕的完整视频的自动化系统。

## 🏗️ 系统架构

```
故事输入 → DeepSeek分镜分析 → 并行生成(音频+视频) → 融合处理 → 最终视频
```

## 📁 项目结构

```
n8n-story-video-project/
├── src/                    # 核心源码
│   ├── comfyui/           # ComfyUI集成
│   │   ├── api_server.py  # ComfyUI API封装服务
│   │   └── workflows/     # ComfyUI工作流
│   ├── fusion/            # 音视频融合
│   │   ├── fusion_server.py
│   │   └── video_processor.py
│   └── utils/             # 工具类
├── workflows/             # N8N工作流
│   ├── n8n_workflow_production.json
│   └── archive/           # 历史版本
├── api/                   # 外部API集成
│   ├── siliconflow/       # SiliconFlow API
│   └── deepseek/          # DeepSeek API
├── tests/                 # 测试文件
│   ├── fixtures/          # 测试数据
│   └── *.py              # 测试脚本
├── docs/                  # 文档
├── scripts/               # 部署和工具脚本
├── output/                # 输出文件
│   ├── videos/            # 生成的视频
│   ├── audio/             # 生成的音频
│   └── logs/              # 日志文件
└── temp/                  # 临时文件
```

## 🚀 快速开始

### 1. 启动ComfyUI API服务
```bash
cd src/comfyui
python api_server.py
```

### 2. 启动融合服务
```bash
cd src/fusion
python fusion_server.py
```

### 3. 导入N8N工作流
1. 打开N8N: http://localhost:5678
2. 导入 `workflows/n8n_workflow_production.json`
3. 配置API密钥和服务地址

## 🔧 配置

### 环境变量
- `COMFYUI_URL`: ComfyUI服务地址 (默认: http://117.50.205.80:8188)
- `DEEPSEEK_API_KEY`: DeepSeek API密钥
- `SILICONFLOW_API_KEY`: SiliconFlow API密钥

### 服务地址
- ComfyUI API: http://localhost:8001
- 融合服务: http://localhost:8002
- N8N: http://localhost:5678

## 📊 功能特性

- ✅ 故事分镜自动分析 (DeepSeek)
- ✅ 语音合成 (Index-TTS)
- ✅ 视频生成 (Wan2.2-T2V-14B)
- ✅ 字幕叠加
- ✅ 音视频融合
- ✅ 并行处理优化
- ✅ 错误处理和重试

## 🛠️ 开发

### 运行测试
```bash
cd tests
python test_audio.py
python test_video.py
python test_integration.py
```

### 部署
```bash
./scripts/deploy.sh
```

## 📞 支持

如有问题请查看 `docs/` 目录中的详细文档。

---

**项目状态**: 开发中
**最后更新**: 2025-09-05
