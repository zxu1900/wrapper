# n8n故事转视频项目 - 对话上下文记录

## 📋 项目背景

本项目旨在将故事内容自动转换为包含语音、视频和字幕的完整视频。项目分为三个阶段：

1. **阶段1**: DeepSeek故事分析和分镜设计
2. **阶段2**: SiliconFlow API集成（音频、视频生成）
3. **阶段3**: n8n工作流集成和自动化

## 🔍 当前问题状态

### ✅ 已完成
- DeepSeek API集成和分镜设计
- SiliconFlow音频生成API（TTS）
- SiliconFlow视频生成API（T2V）
- 音频、视频、字幕融合功能
- n8n工作流基础架构
- 并行执行测试框架

### 🔧 当前问题
- n8n工作流执行时在某个节点失败
- 需要进一步调试Merge节点的并行执行

## 🎯 关键发现

### API测试结果
- **SiliconFlow音频API**: ✅ 正常，返回27KB的MP3音频数据
- **SiliconFlow视频API**: ✅ 正常，返回requestId
- **n8n API**: ✅ 正常，可以创建、激活、触发workflow

### 执行记录分析
- **workflow触发**: ✅ 成功（200状态码）
- **执行时间**: 36秒（从07:58:49到07:59:25）
- **执行状态**: ❌ error
- **错误信息**: 不完整，只显示"未知错误"

## 🔧 调试步骤

### 1. 检查n8n日志
```bash
docker logs n8n-with-env --tail 50
```

### 2. 检查执行记录
```bash
python check_execution.py
python check_latest_execution.py
```

### 3. 测试API连接
```bash
python test_siliconflow_api.py
python test_n8n_api.py
```

## 📁 重要文件说明

### 核心文件
- `n8n_workflow_simple_merge.json` - 当前使用的工作流配置
- `test_siliconflow_api.py` - SiliconFlow API测试
- `test_existing_workflow.py` - n8n工作流测试
- `check_execution.py` - 执行记录检查

### API密钥（请通过环境变量设置）
- **SiliconFlow**: 请设置 `SILI_FLOW_API_KEY` 环境变量
- **DeepSeek**: 请设置 `DEEPSEEK_API_KEY` 环境变量
- **n8n**: 请设置 `N8N_API_KEY` 环境变量

## 🚀 下一步计划

### 短期目标
1. 在新机器上恢复项目
2. 在浏览器中手动调试n8n工作流
3. 解决Merge节点的并行执行问题
4. 测试完整的端到端流程

### 调试重点
1. **检查Merge节点配置** - 确保使用正确的合并模式
2. **查看详细错误信息** - 在浏览器中查看每个节点的执行状态
3. **验证数据流** - 确保音频和视频数据正确传递

## 📝 重要命令

### 启动项目
```bash
cd n8n_project_backup
./quick_start.sh
```

### 测试API
```bash
python test_siliconflow_api.py
python test_n8n_api.py
```

### 检查状态
```bash
docker ps
docker logs n8n-with-env
python check_execution.py
```

## 🎯 关键问题

### 问题1: n8n工作流执行失败
**现象**: 工作流触发成功但执行失败
**可能原因**: 
- Merge节点配置问题
- API调用失败
- 数据传递问题

### 问题2: 并行执行问题
**现象**: 音频和视频分支不同步
**解决方案**:
- 使用Merge节点: `mode: "combine", combineBy: "combineAll"`
- 或使用自定义Code节点等待两个分支

## 📞 联系信息

如有问题，请检查：
1. API密钥是否正确设置
2. Docker容器是否正常运行
3. 网络连接是否正常
4. 相关日志文件

---

**对话时间**: 2025-09-04
**项目状态**: 开发中
**主要问题**: n8n工作流调试
**下一步**: 在新机器上恢复并调试


