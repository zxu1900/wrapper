# ComfyUI Docker 配置指南

## 📋 配置概览

我们已经完成了ComfyUI Docker配置的所有关键问题：

### ✅ 已解决的问题
1. **模型目录映射**: `/home/frankyxu/Code/ComfyUI/models` → `/workspace/ComfyUI/models`
2. **容器内路径**: ComfyUI运行在 `/workspace/ComfyUI` 目录
3. **端口暴露**: 8188端口对宿主机和其他容器开放
4. **GPU支持**: 使用 `runtime: nvidia` 配置
5. **目录权限**: 自动设置正确的访问权限

## 🗂️ 目录映射配置

### 宿主机目录结构
```
/home/frankyxu/Code/ComfyUI/
├── models/          # 137GB AI模型文件
│   ├── checkpoints/ # 2个文件
│   ├── vae/         # 4个文件
│   ├── loras/       # 13个文件
│   └── ...
├── output/          # 生成的输出文件
├── input/           # 输入文件
├── user/            # 用户配置
└── custom_nodes/    # 自定义节点
```

### 容器内映射
```
/workspace/ComfyUI/
├── models/          # → /home/frankyxu/Code/ComfyUI/models (只读)
├── output/          # → /home/frankyxu/Code/ComfyUI/output
├── input/           # → /home/frankyxu/Code/ComfyUI/input
├── user/            # → /home/frankyxu/Code/ComfyUI/user
└── custom_nodes/    # → /home/frankyxu/Code/ComfyUI/custom_nodes (只读)
```

## 🐳 Docker Compose 配置

### 主配置文件 (`docker-compose.yml`)
```yaml
services:
  comfyui:
    image: comfyui:latest
    container_name: comfyui
    ports:
      - "8188:8188"  # Web UI端口
    volumes:
      - /home/frankyxu/Code/ComfyUI/models:/workspace/ComfyUI/models
      - /home/frankyxu/Code/ComfyUI/output:/workspace/ComfyUI/output
      - /home/frankyxu/Code/ComfyUI/input:/workspace/ComfyUI/input
      - /home/frankyxu/Code/ComfyUI/user:/workspace/ComfyUI/user
      - /home/frankyxu/Code/ComfyUI/custom_nodes:/workspace/ComfyUI/custom_nodes
    runtime: nvidia
    working_dir: /workspace/ComfyUI
    command: ["python", "main.py", "--dont-print-server", "--listen", "0.0.0.0", "--lowvram"]
```

### 测试配置文件 (`docker-compose.comfyui-test.yml`)
- 包含健康检查
- 模型和自定义节点设为只读
- 添加了更详细的环境变量

## 🚀 使用方法

### 1. 设置目录结构
```bash
./setup_comfyui_directories.sh
```

### 2. 快速测试ComfyUI
```bash
./quick_test_comfyui.sh
```

### 3. 启动完整服务栈
```bash
./start_all_services.sh
```

### 4. 单独测试ComfyUI
```bash
docker-compose -f docker-compose.comfyui-test.yml up -d
```

## 🌐 访问地址

### 从宿主机访问
- ComfyUI Web UI: `http://localhost:8188`
- ComfyUI API: `http://localhost:8188/api/*`

### 从其他容器访问
- ComfyUI服务: `http://comfyui:8188`
- 用于ComfyUI API包装器: `COMFYUI_URL=http://comfyui:8188`

## 🔧 管理命令

### 查看服务状态
```bash
docker-compose ps
```

### 查看ComfyUI日志
```bash
docker-compose logs -f comfyui
```

### 重启ComfyUI服务
```bash
docker-compose restart comfyui
```

### 停止所有服务
```bash
docker-compose down
```

## 🔍 故障排除

### 1. GPU不可访问
```bash
# 检查NVIDIA驱动
nvidia-smi

# 修复GPU支持
./fix_gpu_support.sh
```

### 2. 目录权限问题
```bash
# 重新设置权限
./setup_comfyui_directories.sh
```

### 3. 容器无法启动
```bash
# 查看详细日志
docker-compose logs comfyui

# 检查镜像是否存在
docker images | grep comfyui
```

### 4. 端口冲突
```bash
# 检查端口占用
netstat -tlnp | grep 8188

# 修改端口映射
# 编辑docker-compose.yml中的端口配置
```

## 📊 性能优化

### GPU内存管理
- 容器会自动检测GPU内存
- 大模型加载时可能需要调整显存分配

### 存储优化
- 模型目录设为只读，防止意外修改
- 输出目录定期清理，避免磁盘空间不足

### 网络优化
- 使用Docker内部网络通信，减少延迟
- ComfyUI API包装器通过内部网络访问ComfyUI

## 🎯 下一步集成

### 与n8n工作流集成
1. ComfyUI API包装器已配置为访问 `http://comfyui:8188`
2. n8n工作流通过 `http://host.docker.internal:8001` 访问API包装器
3. 完整的音视频生成流程已就绪

### 测试工作流
- 导入: `workflows/n8n_workflow_simple_loop.json`
- 测试故事转视频功能

## 📝 配置文件清单

- ✅ `docker-compose.yml` - 主服务配置
- ✅ `docker-compose.comfyui-test.yml` - 测试配置
- ✅ `setup_comfyui_directories.sh` - 目录设置脚本
- ✅ `quick_test_comfyui.sh` - 快速测试脚本
- ✅ `test_comfyui_docker.sh` - 详细测试脚本 