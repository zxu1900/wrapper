# 启动脚本使用指南

## 📋 概述

`start_local_api.sh` 脚本现在可以同时启动两个必要的服务：
- **ComfyUI API包装器** (端口8001)
- **Fusion服务** (端口8002)

## 🚀 使用方法

### 1. 启动所有服务
```bash
./start_local_api.sh
```

### 2. 服务地址
- ComfyUI API包装器: `http://127.0.0.1:8001`
- Fusion服务: `http://127.0.0.1:8002`

### 3. 停止服务
按 `Ctrl+C` 停止所有服务

## 📊 服务状态检查

### ComfyUI API包装器健康检查
```bash
curl http://127.0.0.1:8001/health
```

### Fusion服务健康检查
```bash
curl http://127.0.0.1:8002/health
```

## 📝 日志文件

- **ComfyUI API**: 控制台输出
- **Fusion服务**: `output/logs/fusion_server.log`

查看Fusion服务日志：
```bash
tail -f output/logs/fusion_server.log
```

## 🔧 修改内容

### 1. Fusion服务端口修改
- **之前**: 端口5000
- **现在**: 端口8002
- **文件**: `src/fusion/fusion_server.py`

### 2. 启动脚本增强
- 后台启动Fusion服务
- 前台启动ComfyUI API包装器
- 自动创建日志目录
- 信号处理和清理函数
- 服务状态检查

## 📋 兼容的Workflow文件

以下workflow文件已正确配置使用端口8002：
- ✅ `n8n_workflow_python_async_fixed_corrected_v2.json`
- ✅ `n8n_workflow_python_async_api_fixed.json`
- ✅ `n8n_workflow_python_async_fixed_corrected_v3.json`

## ⚠️ 需要更新的文件

以下workflow文件仍使用旧端口，需要手动更新：
- ❌ `n8n_workflow_python_async_fixed_corrected.json` (使用端口8001)
- ❌ `n8n_workflow_python_async_fixed.json` (使用端口8001)

### 手动更新方法
在workflow JSON文件中查找并替换：
```json
// 查找
"url": "http://host.docker.internal:8001/api/fusion/submit"

// 替换为
"url": "http://host.docker.internal:8002/api/fusion/process"
```

## 🛠️ 故障排除

### 1. Fusion服务启动失败
检查日志：
```bash
cat output/logs/fusion_server.log
```

### 2. 端口冲突
确保端口8001和8002没有被其他程序占用：
```bash
lsof -i :8001
lsof -i :8002
```

### 3. ComfyUI未运行
确保ComfyUI服务在端口8188运行：
```bash
curl http://127.0.0.1:8188/
```

### 4. 权限问题
确保脚本可执行：
```bash
chmod +x start_local_api.sh
```

## 🔄 服务架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   n8n Workflow  │───▶│  ComfyUI API    │───▶│    ComfyUI      │
│                 │    │  (Port 8001)    │    │  (Port 8188)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │
         ▼
┌─────────────────┐
│  Fusion Service │
│  (Port 8002)    │
└─────────────────┘
```

## 📞 API端点

### ComfyUI API包装器 (8001)
- `POST /api/audio/generate` - 音频生成
- `POST /api/video/submit` - 视频提交
- `GET /api/video/status` - 视频状态
- `POST /api/video/merge` - 视频合并
- `GET /health` - 健康检查

### Fusion服务 (8002)
- `POST /api/fusion/process` - 融合处理
- `GET /api/fusion/status/<task_id>` - 状态查询
- `GET /api/fusion/download/<task_id>` - 下载结果
- `GET /health` - 健康检查

## 🎯 推荐使用

建议使用最新的workflow文件：
- **主要使用**: `n8n_workflow_python_async_fixed_corrected_v3.json`
- **备用**: `n8n_workflow_python_async_api_fixed.json`

这些文件已经过完整测试，包含三输入合并节点和正确的端口配置。 