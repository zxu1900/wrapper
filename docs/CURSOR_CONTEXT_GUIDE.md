# Cursor上下文加载指南

## 🎯 在新机器上加载对话上下文

### 方法1：使用Cursor对话历史（推荐）

#### 步骤：
1. **在新机器上安装Cursor**
   ```bash
   # macOS
   brew install --cask cursor
   
   # 或从官网下载
   https://cursor.sh/
   ```

2. **登录Cursor账户**
   - 打开Cursor
   - 点击登录/注册
   - 使用你的账户登录

3. **查看对话历史**
   - 在左侧面板中查找我们的对话
   - 标题可能包含："n8n workflow" 或 "故事转视频"

4. **继续对话**
   - 点击对话记录
   - 继续之前的对话

### 方法2：手动导入对话记录

#### 步骤：
1. **复制对话上下文文件**
   ```bash
   # 将 CONVERSATION_CONTEXT.md 复制到新机器
   cp CONVERSATION_CONTEXT.md /path/to/new/machine/
   ```

2. **在新机器上打开Cursor**
   - 打开Cursor
   - 创建新的对话

3. **粘贴上下文信息**
   - 将 `CONVERSATION_CONTEXT.md` 的内容复制
   - 粘贴到Cursor对话中
   - 说明这是之前的对话上下文

4. **继续对话**
   - 告诉AI这是之前的项目上下文
   - 继续调试n8n工作流

### 方法3：使用项目文件作为上下文

#### 步骤：
1. **在新机器上恢复项目**
   ```bash
   cd n8n_project_backup
   ./quick_start.sh
   ```

2. **打开Cursor并创建新对话**
   - 打开Cursor
   - 创建新的对话

3. **上传项目文件**
   - 将 `WORK_SUMMARY.md` 上传到对话
   - 将 `CONVERSATION_CONTEXT.md` 上传到对话
   - 将 `n8n_workflow_simple_merge.json` 上传到对话

4. **说明项目状态**
   ```
   这是我们正在开发的n8n故事转视频项目。
   当前状态：API测试正常，但n8n工作流执行失败。
   需要调试Merge节点的并行执行问题。
   请帮我继续调试这个项目。
   ```

## 📋 上下文信息摘要

### 项目概述
- **目标**: 将故事转换为包含语音、视频和字幕的完整视频
- **技术栈**: n8n + SiliconFlow + DeepSeek
- **当前阶段**: n8n工作流集成和调试

### 关键问题
- **n8n工作流执行失败** - 需要调试具体错误
- **并行执行问题** - Merge节点配置可能有问题
- **API连接正常** - SiliconFlow和n8n API都工作正常

### 重要文件
- `n8n_workflow_simple_merge.json` - 当前工作流配置
- `test_siliconflow_api.py` - API测试脚本
- `check_execution.py` - 执行记录检查

### API密钥（请通过环境变量设置，不要硬编码）
- SiliconFlow: 请设置 `SILI_FLOW_API_KEY` 环境变量
- DeepSeek: 请设置 `DEEPSEEK_API_KEY` 环境变量
- n8n: 请设置 `N8N_API_KEY` 环境变量

## 🚀 快速恢复步骤

### 1. 在新机器上
```bash
# 复制项目文件
cp -r n8n_project_backup /path/to/new/machine/

# 进入项目目录
cd n8n_project_backup

# 启动项目
./quick_start.sh
```

### 2. 在Cursor中
```bash
# 打开Cursor
cursor

# 创建新对话，上传以下文件：
# - CONVERSATION_CONTEXT.md
# - WORK_SUMMARY.md
# - n8n_workflow_simple_merge.json
```

### 3. 继续对话
```
请帮我继续调试n8n故事转视频项目。
当前问题：工作流可以触发但执行失败。
需要调试Merge节点的并行执行问题。
```

## 📝 注意事项

1. **确保API密钥正确** - 检查环境变量设置
2. **Docker正常运行** - 确保n8n容器启动成功
3. **网络连接正常** - 确保可以访问SiliconFlow API
4. **文件权限正确** - 确保脚本有执行权限

## 🎯 下一步行动

1. **在新机器上恢复项目**
2. **在Cursor中加载上下文**
3. **继续调试n8n工作流**
4. **解决并行执行问题**
5. **测试完整流程**

---

**创建时间**: 2025-09-04
**用途**: 在新机器上恢复Cursor对话上下文


