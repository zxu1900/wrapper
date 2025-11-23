# 工作迁移包 - n8n ComfyUI 项目

## 📋 项目概述

我们正在开发一个**故事转视频**的完整系统，使用本地ComfyUI替代远程SiliconFlow API来降低成本。

### 当前状态
- ✅ n8n工作流基础架构完成
- ✅ ComfyUI API包装器开发完成
- ✅ Docker服务栈配置完成
- ✅ 简化循环工作流创建完成
- ❌ **NVIDIA驱动版本不匹配问题待修复**

## 🚨 当前问题

### NVIDIA驱动版本不匹配
```bash
# 错误信息
nvidia-smi
# Failed to initialize NVML: Driver/library version mismatch
# NVML library version: 570.172

# 版本状态
内核模块版本: 570.133.07 (旧)
NVML库版本: 570.172 (新) 
驱动包版本: 570.172.08 (新)
```

**原因**: 昨天的Docker GPU配置操作导致驱动版本不匹配

## 📁 关键文件清单

### 核心工作流文件
```
workflows/
├── n8n_workflow_simple_loop.json          # ✅ 修复后的简化循环工作流
└── archive/
    └── n8n_workflow_local_comfyui.json    # 之前有问题的工作流
```

### Docker服务配置
```
docker-compose.yml                         # ✅ 主要服务编排
docker-compose.gpu-legacy.yml             # ✅ 兼容旧版GPU配置
Dockerfile.comfyui_api                    # ✅ ComfyUI API服务镜像
Dockerfile.fusion_api                     # ✅ 视频融合服务镜像
```

### 启动和修复脚本
```
start_all_services.sh                     # ✅ 一键启动所有服务
fix_gpu_support.sh                        # ✅ GPU支持修复脚本
reinstall_docker_gpu.sh                   # ✅ Docker GPU重装脚本
fix_nvidia_driver.sh                      # ✅ NVIDIA驱动修复脚本
test_comfyui_gpu.sh                       # ✅ GPU测试脚本
```

### API服务代码
```
src/comfyui/local_api_server.py           # ✅ ComfyUI API包装器
src/fusion/fusion_server.py               # ✅ 视频融合服务
src/config.py                             # ✅ 项目配置
```

### 测试和调试
```
test_simple_loop.py                       # ✅ 简化循环逻辑测试
test_local_system.py                      # ✅ 本地系统测试
test_docker_network.py                    # ✅ Docker网络测试
```

### 文档
```
docs/
├── DOCKER_DEPLOYMENT_GUIDE.md            # ✅ Docker完整部署指南
├── DEBUG_SESSION_SUMMARY.md              # ✅ 调试会话总结
└── WORK_MIGRATION_PACKAGE.md             # ✅ 本文档
```

## 🔧 已解决的问题

### 1. n8n工作流变量传递问题
**问题**: splitInBatches节点无法正确传递变量，导致API收到模板字符串
**解决**: 创建简化循环工作流，使用Function节点手动管理循环状态

### 2. Docker网络连接问题  
**问题**: n8n容器无法访问宿主机的127.0.0.1:8001
**解决**: 修改为host.docker.internal:8001

### 3. Docker GPU支持问题
**问题**: Docker无法识别GPU设备
**解决**: 重新安装Docker和nvidia-container-toolkit

## 🎯 下一步工作计划

### 立即任务（另一台机器）
1. **修复NVIDIA驱动**
   ```bash
   ./fix_nvidia_driver.sh
   # 或者直接重启系统
   sudo reboot
   ```

2. **验证GPU功能**
   ```bash
   nvidia-smi
   ./test_comfyui_gpu.sh
   ```

### 后续任务
1. **重新构建ComfyUI镜像**（GPU可用后）
2. **启动完整服务栈**
   ```bash
   ./start_all_services.sh
   ```

3. **导入并测试工作流**
   - 导入: `workflows/n8n_workflow_simple_loop.json`
   - 测试故事转视频功能

## 🚀 快速恢复步骤

### 在新机器上恢复工作

1. **克隆项目**
   ```bash
   git clone [项目地址] n8n_learning
   cd n8n_learning
   ```

2. **检查系统环境**
   ```bash
   nvidia-smi  # 检查GPU
   docker --version  # 检查Docker
   ```

3. **修复NVIDIA驱动**（如果有问题）
   ```bash
   chmod +x *.sh
   ./fix_nvidia_driver.sh
   ```

4. **配置Docker GPU支持**
   ```bash
   ./fix_gpu_support.sh
   ```

5. **启动服务**
   ```bash
   ./start_all_services.sh
   ```

## 📊 系统要求

### 硬件要求
- NVIDIA GPU（推荐8GB+ VRAM）
- 16GB+ RAM
- 50GB+ 存储空间

### 软件要求
- Ubuntu 20.04/22.04/24.04
- NVIDIA驱动 >= 470
- Docker >= 20.10
- Docker Compose >= 2.0

## 🔍 故障排除快速参考

### NVIDIA驱动问题
```bash
# 检查驱动状态
nvidia-smi
cat /proc/driver/nvidia/version
dpkg -l | grep nvidia-driver

# 修复方法
./fix_nvidia_driver.sh
```

### Docker GPU问题
```bash
# 测试GPU支持
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi

# 修复方法
./fix_gpu_support.sh
```

### 服务连接问题
```bash
# 检查服务状态
docker-compose ps
curl http://localhost:8001/api/status
curl http://localhost:5678/healthz
```

## 📞 恢复工作时的检查清单

- [ ] NVIDIA驱动正常工作
- [ ] Docker GPU支持正常
- [ ] 所有脚本有执行权限
- [ ] 服务端口未被占用
- [ ] n8n数据卷存在
- [ ] ComfyUI模型文件就位

## 💾 数据备份

### 重要数据位置
```
n8n_data/                    # n8n工作流数据（Docker卷）
ComfyUI/models/              # AI模型文件
ComfyUI/output/              # 生成的音视频文件
output/                      # 项目输出文件
```

### 备份命令
```bash
# 备份n8n数据
docker run --rm -v n8n_data:/data -v $(pwd):/backup alpine tar czf /backup/n8n_backup.tar.gz /data

# 备份ComfyUI数据
tar czf comfyui_backup.tar.gz ComfyUI/ output/
```

---

## 📝 工作日志

### 2025-09-15
- ✅ 创建简化循环工作流解决变量传递问题
- ✅ 重新安装Docker和GPU支持
- ✅ 创建完整的Docker服务栈
- ❌ NVIDIA驱动版本不匹配问题出现
- 📋 准备工作迁移包

### 下次会话目标
- 🎯 修复NVIDIA驱动问题
- 🎯 完成ComfyUI GPU测试
- 🎯 启动完整服务并测试工作流 