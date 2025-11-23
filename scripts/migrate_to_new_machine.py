#!/usr/bin/env python3
"""
新机器迁移脚本
"""

import os
import subprocess
import sys

def run_command(command, description):
    """运行命令并显示结果"""
    print(f"🔧 {description}")
    print(f"   $ {command}")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"   ✅ 成功")
            if result.stdout.strip():
                print(f"   输出: {result.stdout.strip()}")
        else:
            print(f"   ❌ 失败: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"   ❌ 异常: {e}")
        return False
    
    return True

def check_docker():
    """检查Docker是否安装"""
    print("🔍 检查Docker安装状态")
    
    if not run_command("docker --version", "检查Docker版本"):
        print("❌ Docker未安装，请先安装Docker")
        return False
    
    if not run_command("docker ps", "检查Docker服务"):
        print("❌ Docker服务未启动，请启动Docker")
        return False
    
    return True

def check_python_deps():
    """检查Python依赖"""
    print("🔍 检查Python依赖")
    
    try:
        import requests
        print("✅ requests库已安装")
    except ImportError:
        print("📦 安装requests库")
        if not run_command("pip install requests", "安装requests"):
            return False
    
    return True

def setup_environment():
    """设置环境变量"""
    print("🔧 设置环境变量")
    
    # 从环境变量读取，不要硬编码
    env_vars = {
        "SILI_FLOW_API_KEY": os.getenv("SILI_FLOW_API_KEY", ""),
        "DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY", ""),
        "N8N_API_KEY": os.getenv("N8N_API_KEY", "")
    }
    
    missing_keys = [key for key, value in env_vars.items() if not value]
    if missing_keys:
        print(f"   ⚠️  警告: 以下环境变量未设置: {', '.join(missing_keys)}")
        print("   请设置环境变量后再运行此脚本")
        return False
    
    for key in env_vars.keys():
        print(f"   ✅ 检查 {key} (已从环境变量读取)")
    
    return True

def start_n8n():
    """启动n8n容器"""
    print("🚀 启动n8n容器")
    
    # 停止可能存在的容器
    run_command("docker stop n8n-with-env 2>/dev/null || true", "停止现有容器")
    run_command("docker rm n8n-with-env 2>/dev/null || true", "删除现有容器")
    
    # 启动新容器
    docker_cmd = (
        "docker run -d --name n8n-with-env -p 5678:5678 "
        f"-e SILI_FLOW_API_KEY={os.getenv('SILI_FLOW_API_KEY', '')} "
        "n8nio/n8n"
    )
    
    if not run_command(docker_cmd, "启动n8n容器"):
        return False
    
    print("⏳ 等待n8n启动...")
    import time
    time.sleep(10)
    
    return True

def test_apis():
    """测试API连接"""
    print("🔍 测试API连接")
    
    # 测试SiliconFlow API
    if not run_command("python test_siliconflow_api.py", "测试SiliconFlow API"):
        print("⚠️  SiliconFlow API测试失败，但继续...")
    
    # 测试n8n API
    if not run_command("python test_n8n_api.py", "测试n8n API"):
        print("⚠️  n8n API测试失败，但继续...")
    
    return True

def main():
    print("🎯 n8n故事转视频项目 - 新机器迁移脚本")
    print("=" * 60)
    
    # 1. 检查Docker
    if not check_docker():
        print("❌ Docker检查失败，请先安装并启动Docker")
        return
    
    # 2. 检查Python依赖
    if not check_python_deps():
        print("❌ Python依赖检查失败")
        return
    
    # 3. 设置环境变量
    if not setup_environment():
        print("❌ 环境变量设置失败")
        return
    
    # 4. 启动n8n
    if not start_n8n():
        print("❌ n8n启动失败")
        return
    
    # 5. 测试API
    if not test_apis():
        print("⚠️  API测试有问题，但n8n已启动")
    
    print("\n" + "=" * 60)
    print("🎉 迁移完成！")
    print("\n📋 下一步操作:")
    print("1. 打开浏览器访问: http://localhost:5678")
    print("2. 导入工作流文件: n8n_workflow_simple_merge.json")
    print("3. 激活工作流并测试")
    print("4. 如有问题，运行: python check_execution.py")
    
    print("\n📁 重要文件:")
    print("- WORK_SUMMARY.md - 项目总结")
    print("- test_siliconflow_api.py - API测试")
    print("- test_existing_workflow.py - 工作流测试")
    print("- check_execution.py - 执行记录检查")

if __name__ == "__main__":
    main()


