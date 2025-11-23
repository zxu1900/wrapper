# Docker完整部署指南

## 🎯 项目概述

本项目使用Docker Compose整合了完整的故事转视频工作流服务栈，包括：
- **n8n工作流引擎** - 自动化编排
- **ComfyUI服务** - GPU加速的AI生成
- **ComfyUI API包装器** - REST API接口
- **视频融合服务** - 音视频后处理

## 🏗️ 服务架构

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   n8n       │    │ ComfyUI API │    │  ComfyUI    │
│   :5678     │───▶│   :8001     │───▶│   :8188     │
└─────────────┘    └─────────────┘    └─────────────┘
                            │
                            ▼
                   ┌─────────────┐
                   │ Fusion API  │
                   │   :8002     │
                   └─────────────┘
```

## 🚀 快速启动

### 1. 一键启动所有服务
```bash
./start_all_services.sh
```

### 2. 手动启动步骤

#### 检查系统要求
```bash
# 检查GPU
nvidia-smi

# 检查Docker
docker --version

# 检查GPU支持
docker run --rm --gpus all nvidia/cuda:11.0-base-ubuntu20.04 nvidia-smi
```

#### 修复GPU支持（如果需要）
```bash
./fix_gpu_support.sh
```

#### 启动服务
```bash
# 创建必要目录
mkdir -p ComfyUI/{models,output,input,user}
mkdir -p output/{videos,audio,logs}

# 创建n8n数据卷
docker volume create n8n_data

# 启动所有服务
docker-compose up -d
```

## 📊 服务状态检查

### 检查所有服务
```bash
docker-compose ps
```

### 查看服务日志
```bash
# 查看所有日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f comfyui
docker-compose logs -f comfyui_api
docker-compose logs -f n8n
```

### 测试服务连接
```bash
# 测试ComfyUI
curl http://localhost:8188/system_stats

# 测试ComfyUI API
curl http://localhost:8001/api/status

# 测试n8n
curl http://localhost:5678/healthz
```

## 🔧 GPU支持配置

### 问题诊断
如果ComfyUI无法访问GPU，按以下步骤检查：

1. **检查NVIDIA驱动**
```bash
nvidia-smi
```

2. **检查nvidia-container-toolkit**
```bash
nvidia-container-runtime --version
```

3. **检查Docker配置**
```bash
cat /etc/docker/daemon.json
docker info | grep -i runtime
```

4. **测试GPU访问**
```bash
./test_comfyui_gpu.sh
```

### 手动修复步骤
```bash
# 1. 安装nvidia-container-toolkit
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# 2. 配置Docker
sudo nvidia-ctk runtime configure --runtime=docker --set-as-default

# 3. 重启Docker
sudo systemctl restart docker

# 4. 测试
docker run --rm --gpus all nvidia/cuda:11.0-base-ubuntu20.04 nvidia-smi
```

## 📁 文件结构

```
n8n_learning/
├── docker-compose.yml              # 主要服务编排
├── Dockerfile.comfyui_api         # ComfyUI API镜像
├── Dockerfile.fusion_api          # 融合服务镜像
├── start_all_services.sh          # 一键启动脚本
├── fix_gpu_support.sh             # GPU支持修复
├── test_comfyui_gpu.sh            # GPU测试脚本
├── ComfyUI/                       # ComfyUI数据目录
│   ├── models/                    # AI模型文件
│   ├── output/                    # 生成结果
│   ├── input/                     # 输入文件
│   └── user/                      # 用户工作流
├── output/                        # 输出目录
│   ├── videos/                    # 视频文件
│   ├── audio/                     # 音频文件
│   └── logs/                      # 日志文件
└── workflows/                     # n8n工作流
    └── n8n_workflow_simple_loop.json
```

## 🌐 服务访问

### Web界面
- **n8n工作流**: http://localhost:5678
- **ComfyUI界面**: http://localhost:8188

### API接口
- **ComfyUI API**: http://localhost:8001
- **融合API**: http://localhost:8002

## 🔄 常用管理命令

### 启动/停止服务
```bash
# 启动所有服务
docker-compose up -d

# 停止所有服务
docker-compose down

# 重启特定服务
docker-compose restart comfyui

# 重新构建并启动
docker-compose up -d --build
```

### 数据管理
```bash
# 备份n8n数据
docker run --rm -v n8n_data:/data -v $(pwd):/backup alpine tar czf /backup/n8n_backup.tar.gz /data

# 恢复n8n数据
docker run --rm -v n8n_data:/data -v $(pwd):/backup alpine tar xzf /backup/n8n_backup.tar.gz -C /
```

### 清理资源
```bash
# 清理停止的容器
docker-compose down --remove-orphans

# 清理未使用的镜像
docker image prune -f

# 完全清理（谨慎使用）
docker-compose down -v --remove-orphans
docker system prune -af
```

## 🐛 故障排除

### ComfyUI无法启动
1. 检查GPU驱动：`nvidia-smi`
2. 检查Docker GPU支持：`./test_comfyui_gpu.sh`
3. 查看日志：`docker-compose logs comfyui`

### API服务连接失败
1. 检查服务状态：`docker-compose ps`
2. 检查网络连接：`docker-compose logs comfyui_api`
3. 测试端口：`curl http://localhost:8001/api/status`

### n8n工作流错误
1. 检查API地址：确保使用`http://comfyui_api:8001`而不是localhost
2. 检查数据格式：查看n8n执行日志
3. 重新导入工作流：`workflows/n8n_workflow_simple_loop.json`

## 📋 下一步

1. **导入工作流**
   - 访问 http://localhost:5678
   - 导入 `workflows/n8n_workflow_simple_loop.json`

2. **测试系统**
   - 运行简单的故事转视频测试
   - 检查输出文件生成

3. **优化配置**
   - 根据GPU内存调整ComfyUI参数
   - 配置适合的AI模型

## 🎉 成功标志

当看到以下状态时，系统部署成功：
- ✅ 所有服务状态为 `Up`
- ✅ GPU在ComfyUI中可用
- ✅ API接口响应正常
- ✅ n8n工作流可以执行 