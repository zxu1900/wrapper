# n8n 故事转视频项目工作总结

## 📋 项目概述

本项目旨在将故事内容自动转换为包含语音、视频和字幕的完整视频。项目分为三个阶段：

1. **阶段1**: DeepSeek故事分析和分镜设计
2. **阶段2**: SiliconFlow API集成（音频、视频生成）
3. **阶段3**: n8n工作流集成和自动化

## 🎯 当前状态

### ✅ 已完成的功能
- DeepSeek API集成和分镜设计
- SiliconFlow音频生成API（TTS）
- SiliconFlow视频生成API（T2V）
- 音频、视频、字幕融合功能
- n8n工作流基础架构
- 并行执行测试框架

### 🔧 当前问题
- n8n工作流执行时在某个节点失败
- 需要进一步调试Merge节点的并行执行

## 📁 重要文件清单

### 🔑 核心配置文件
- `n8n.json` - 原始n8n工作流配置
- `prompt.json` - DeepSeek提示词
- `response.json` - DeepSeek响应示例

### 🚀 API测试文件
- `test_siliconflow_api.py` - SiliconFlow API测试
- `test_n8n_api.py` - n8n API测试
- `test_parallel_workflow.py` - 并行执行测试

### 📊 调试和监控文件
- `check_execution.py` - 执行记录检查
- `check_latest_execution.py` - 最新执行详情
- `test_existing_workflow.py` - 现有工作流测试

### 🔧 工作流配置文件
- `n8n_workflow_simple_merge.json` - 简化合并版本
- `n8n_workflow_with_loop_direct_key.json` - 带循环的直接密钥版本
- `n8n_workflow_2_scenes_debug.json` - 2场景调试版本

### 🎬 多媒体处理文件
- `fusion_api_server.py` - 融合API服务器
- `test_video_fusion.py` - 视频融合测试
- `fused_video.mp4` - 生成的融合视频示例

## 🔑 API密钥和配置

请通过环境变量设置 API 密钥，不要硬编码在代码中：

### SiliconFlow API
```bash
export SILI_FLOW_API_KEY="your-siliconflow-api-key-here"
```

### n8n API
```bash
export N8N_API_KEY="your-n8n-api-key-here"
```

### DeepSeek API
```bash
export DEEPSEEK_API_KEY="your-deepseek-api-key-here"
```

## 🐳 Docker配置

### n8n容器
```bash
# 停止现有容器
docker stop n8n-with-env

# 启动带环境变量的容器（请使用环境变量，不要硬编码）
docker run -d --name n8n-with-env -p 5678:5678 \
  -e SILI_FLOW_API_KEY="${SILI_FLOW_API_KEY}" \
  n8nio/n8n
```

## 🚀 快速启动指南

### 1. 环境准备
```bash
# 安装依赖
pip install requests

# 设置环境变量
source ~/.bashrc
```

### 2. 启动n8n
```bash
# 启动Docker容器（请使用环境变量，不要硬编码）
docker run -d --name n8n-with-env -p 5678:5678 \
  -e SILI_FLOW_API_KEY="${SILI_FLOW_API_KEY}" \
  n8nio/n8n

# 等待启动完成
sleep 10
```

### 3. 测试API
```bash
# 测试SiliconFlow API
python test_siliconflow_api.py

# 测试n8n API
python test_n8n_api.py
```

### 4. 导入工作流
1. 打开浏览器访问 `http://localhost:5678`
2. 导入 `n8n_workflow_simple_merge.json`
3. 激活工作流

### 5. 测试工作流
```bash
# 触发工作流测试
python test_existing_workflow.py
```

## 🔍 调试指南

### 检查n8n状态
```bash
# 查看容器状态
docker ps

# 查看日志
docker logs n8n-with-env --tail 50
```

### 检查执行记录
```bash
# 查看所有执行记录
python check_execution.py

# 查看最新执行详情
python check_latest_execution.py
```

### 测试API连接
```bash
# 测试SiliconFlow API
python test_siliconflow_api.py

# 测试n8n API
python test_n8n_api.py
```

## 📝 已知问题和解决方案

### 问题1: n8n工作流执行失败
**现象**: 工作流触发成功但执行失败
**解决方案**: 
1. 检查n8n日志: `docker logs n8n-with-env`
2. 在浏览器中手动调试工作流
3. 检查Merge节点配置

### 问题2: API密钥认证失败
**现象**: "Authorization failed" 错误
**解决方案**:
1. 确认环境变量设置: `echo $SILI_FLOW_API_KEY`（请确保已正确设置环境变量）
2. 重启Docker容器
3. 检查API密钥有效性

### 问题3: 并行执行问题
**现象**: 音频和视频分支不同步
**解决方案**:
1. 使用Merge节点: `mode: "combine", combineBy: "combineAll"`
2. 或使用自定义Code节点等待两个分支

## 🎯 下一步计划

### 短期目标
1. 修复n8n工作流的执行问题
2. 完善并行执行逻辑
3. 测试完整的端到端流程

### 长期目标
1. 优化视频质量
2. 增加更多故事类型支持
3. 实现批量处理功能

## 📞 联系信息

如有问题，请检查：
1. API密钥是否正确设置
2. Docker容器是否正常运行
3. 网络连接是否正常
4. 相关日志文件

---

**最后更新**: 2025-09-04
**项目状态**: 开发中
**主要问题**: n8n工作流调试


