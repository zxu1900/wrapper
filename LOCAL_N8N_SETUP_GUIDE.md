# 本地n8n + ComfyUI集成设置指南

## 🎯 项目概述

成功将故事转视频工作流从远程GPU服务器迁移到本地RTX 5060环境，实现成本优化和完全自主控制。

## 📋 系统架构

```
故事输入 → DeepSeek分析 → n8n工作流 → 本地API包装器 → ComfyUI → 音频/视频生成
    ↓           ↓           ↓            ↓             ↓
  表单提交    场景分镜    并行处理      API转换       本地生成
    ↓           ↓           ↓            ↓             ↓
  默认故事    JSON解析    循环处理      同步调用      文件输出
```

## 🔧 核心组件

### 1. 本地ComfyUI API包装器
**文件**: `src/comfyui/local_api_server.py`
- 提供与SiliconFlow兼容的API接口
- 音频API: `/api/audio/speech`
- 视频API: `/api/video/submit` 和 `/api/video/status`
- 运行端口: 8001

### 2. n8n工作流
**文件**: `workflows/n8n_workflow_local_comfyui.json`
- 预设小马过河故事
- 使用新的API密钥
- 调用本地API服务 (127.0.0.1:8001)

### 3. 启动脚本
**文件**: `start_local_api.sh`
- 自动检查ComfyUI服务状态
- 安装Python依赖
- 启动API包装器

## 🚀 快速启动

### 步骤1: 启动ComfyUI
```bash
cd /home/frankyxu/Code/ComfyUI
python main.py
```

### 步骤2: 启动本地API服务器
```bash
cd /home/frankyxu/Code/n8n_learning
./start_local_api.sh
```

### 步骤3: 启动n8n (如果未运行)
```bash
# 根据你的n8n部署方式启动
docker start n8n-container-name
# 或者
n8n start
```

### 步骤4: 测试系统
```bash
python3 test_local_system.py
```

## 📝 默认故事内容

表单中预设了以下故事，无需每次输入：

> 小马想过河去城里玩，碰到了一条大河，他不知道深浅，在河边很迷茫。这时个性他碰到了一只松鼠，于是他问松鼠水深吗？小松鼠告诉他水可深了，我有一个小伙伴前阵就在这淹死了。这时候来了一只老牛，他对小马说，别听他瞎说，这水才到我脚踝。小马于是更迷茫了，只能跑回去问妈妈 到底小松鼠说的对，还是老牛说的对。小马妈妈语重心长的跟小马说，咱以后不跟傻子玩，村口有桥，过河走桥就行了。

## 🔑 API配置

### DeepSeek API
- **URL**: https://api.deepseek.com/v1/chat/completions
- **模型**: deepseek-chat
- **API Key**: 请设置 `DEEPSEEK_API_KEY` 环境变量（不要硬编码）

### n8n API
- **URL**: http://localhost:5678/api/v1
- **API Key**: 请设置 `N8N_API_KEY` 环境变量（不要硬编码）

### 本地ComfyUI API
- **URL**: http://127.0.0.1:8001
- **音频**: POST `/api/audio/speech`
- **视频**: POST `/api/video/submit`
- **状态**: GET `/api/status`

## 📊 性能优化

### RTX 5060 8GB优化设置:
- **视频分辨率**: 512x512 (降低显存使用)
- **视频帧数**: 49帧 (约4秒)
- **采样步数**: 15步 (平衡质量和速度)
- **CFG**: 4.0 (稳定生成)
- **帧率**: 12fps (流畅播放)

### 预期性能:
- **音频处理**: 即时 (使用预设文件)
- **视频生成**: 2-5分钟/分镜
- **总处理时间**: 10-30分钟 (取决于分镜数量)

## 🔍 工作流程

1. **故事输入** - 用户提交故事或使用默认故事
2. **DeepSeek分析** - 自动分镜，生成4-6个场景
3. **场景循环处理** - 每个分镜并行生成音频和视频
4. **本地API调用** - 通过包装器调用ComfyUI
5. **结果合并** - 收集所有分镜结果
6. **最终输出** - 生成完整的视频内容

## 🛠️ 故障排除

### 常见问题

#### 1. ComfyUI连接失败
```bash
# 检查ComfyUI是否运行
curl http://127.0.0.1:8188/
```

#### 2. 本地API服务启动失败
```bash
# 检查端口占用
netstat -tlnp | grep :8001
# 安装依赖
pip install flask requests
```

#### 3. n8n工作流执行失败
- 检查API密钥是否正确
- 验证本地API服务是否运行
- 查看n8n执行日志

#### 4. 视频生成失败
- 检查显存使用情况
- 降低分辨率或帧数
- 检查ComfyUI模型文件

### 日志查看
```bash
# ComfyUI日志 - 控制台输出
# 本地API日志 - start_local_api.sh输出
# n8n日志 - 浏览器界面查看
```

## 📈 监控指标

### 关键指标
- **API响应时间**: < 5秒
- **视频生成时间**: 2-5分钟/分镜
- **成功率**: > 95%
- **显存使用**: < 7GB

### 监控方法
- 使用 `nvidia-smi` 监控GPU
- 检查API服务日志
- 观察n8n执行状态

## 🎉 测试验证

运行完整测试：
```bash
python3 test_local_system.py
```

测试内容：
- ✅ 本地API服务状态
- ✅ 音频生成功能
- ✅ 视频生成功能  
- ✅ n8n连接状态
- ✅ 工作流导入

## 📋 使用说明

1. **访问n8n界面**: http://localhost:5678
2. **找到工作流**: "本地ComfyUI故事转视频工作流"
3. **激活工作流**: 点击右上角激活开关
4. **测试工作流**: 
   - 可以使用预设的小马过河故事
   - 或者输入自定义故事
5. **查看结果**: 在执行历史中查看生成的音频和视频

## 💡 扩展建议

1. **集成本地TTS**: 替换预设音频文件
2. **添加字幕生成**: 自动生成视频字幕
3. **视频后处理**: 添加转场效果和背景音乐
4. **批量处理**: 支持多个故事同时处理
5. **Web界面**: 创建独立的Web界面

---

**设置完成时间**: 2025-01-09  
**状态**: 就绪可用  
**维护者**: AI助手  
**版本**: v1.0 