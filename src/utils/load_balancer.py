#!/usr/bin/env python3
"""
ComfyUI 节点负载均衡器
支持轮询、随机等负载均衡策略
"""

import os
import random
from typing import List, Optional
from enum import Enum


class LoadBalancerStrategy(Enum):
    """负载均衡策略"""
    ROUND_ROBIN = "round_robin"  # 轮询
    RANDOM = "random"             # 随机
    LEAST_CONNECTIONS = "least_connections"  # 最少连接（未实现）


class ComfyUILoadBalancer:
    """ComfyUI 节点负载均衡器"""
    
    def __init__(self, nodes_str: str, strategy: LoadBalancerStrategy = LoadBalancerStrategy.ROUND_ROBIN):
        """
        初始化负载均衡器
        
        Args:
            nodes_str: 节点列表字符串，逗号分隔，例如: "http://192.168.1.101:8188,http://192.168.1.102:8188"
            strategy: 负载均衡策略
        """
        self.nodes = self._parse_nodes(nodes_str)
        self.strategy = strategy
        self._round_robin_index = 0
        
        if not self.nodes:
            raise ValueError(f"No valid ComfyUI nodes provided: {nodes_str}")
    
    def _parse_nodes(self, nodes_str: str) -> List[str]:
        """解析节点字符串"""
        if not nodes_str:
            return []
        
        nodes = []
        for node in nodes_str.split(','):
            node = node.strip()
            if node:
                # 确保 URL 格式正确
                if not node.startswith('http://') and not node.startswith('https://'):
                    node = f"http://{node}"
                nodes.append(node)
        
        return nodes
    
    def get_node(self, index: Optional[int] = None) -> str:
        """
        获取一个 ComfyUI 节点
        
        Args:
            index: 可选的索引，用于轮询策略
            
        Returns:
            ComfyUI 节点 URL
        """
        if not self.nodes:
            raise ValueError("No ComfyUI nodes available")
        
        if len(self.nodes) == 1:
            return self.nodes[0]
        
        if self.strategy == LoadBalancerStrategy.ROUND_ROBIN:
            if index is not None:
                # 使用提供的索引（例如 scene_index）
                return self.nodes[index % len(self.nodes)]
            else:
                # 使用内部计数器
                node = self.nodes[self._round_robin_index % len(self.nodes)]
                self._round_robin_index += 1
                return node
        
        elif self.strategy == LoadBalancerStrategy.RANDOM:
            return random.choice(self.nodes)
        
        else:
            # 默认返回第一个节点
            return self.nodes[0]
    
    def get_all_nodes(self) -> List[str]:
        """获取所有节点列表"""
        return self.nodes.copy()
    
    def get_node_count(self) -> int:
        """获取节点数量"""
        return len(self.nodes)


def create_load_balancer_from_env(
    env_var: str,
    default: str = "",
    strategy: LoadBalancerStrategy = LoadBalancerStrategy.ROUND_ROBIN
) -> ComfyUILoadBalancer:
    """
    从环境变量创建负载均衡器
    
    Args:
        env_var: 环境变量名称
        default: 默认值
        strategy: 负载均衡策略
        
    Returns:
        ComfyUILoadBalancer 实例
    """
    nodes_str = os.getenv(env_var, default)
    return ComfyUILoadBalancer(nodes_str, strategy)


# 全局负载均衡器实例（延迟初始化）
_image_load_balancer: Optional[ComfyUILoadBalancer] = None
_video_load_balancer: Optional[ComfyUILoadBalancer] = None


def get_image_load_balancer() -> ComfyUILoadBalancer:
    """获取图像生成负载均衡器（单例）"""
    global _image_load_balancer
    if _image_load_balancer is None:
        _image_load_balancer = create_load_balancer_from_env(
            'COMFYUI_IMAGE_NODES',
            default=os.getenv('COMFYUI_URL', 'http://localhost:8188')
        )
    return _image_load_balancer


def get_video_load_balancer() -> ComfyUILoadBalancer:
    """获取视频生成负载均衡器（单例）"""
    global _video_load_balancer
    if _video_load_balancer is None:
        _video_load_balancer = create_load_balancer_from_env(
            'COMFYUI_VIDEO_NODES',
            default=os.getenv('COMFYUI_URL', 'http://localhost:8188')
        )
    return _video_load_balancer


if __name__ == '__main__':
    # 测试代码
    print("=== ComfyUI Load Balancer Test ===\n")
    
    # 测试1: 轮询策略
    print("Test 1: Round Robin")
    lb = ComfyUILoadBalancer(
        "http://192.168.1.101:8188,http://192.168.1.102:8188,http://192.168.1.103:8188"
    )
    print(f"Total nodes: {lb.get_node_count()}")
    for i in range(6):
        print(f"  Request {i}: {lb.get_node(i)}")
    
    print("\nTest 2: Random")
    lb_random = ComfyUILoadBalancer(
        "http://192.168.1.101:8188,http://192.168.1.102:8188",
        strategy=LoadBalancerStrategy.RANDOM
    )
    for i in range(5):
        print(f"  Request {i}: {lb_random.get_node()}")
    
    print("\nTest 3: Single Node")
    lb_single = ComfyUILoadBalancer("http://192.168.1.101:8188")
    for i in range(3):
        print(f"  Request {i}: {lb_single.get_node(i)}")


