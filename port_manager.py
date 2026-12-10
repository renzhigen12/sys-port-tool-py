#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统端口管理工具
功能：
1. 查看系统中已使用的端口
2. 根据端口查询被哪些进程占用
3. 手动杀死占用端口的进程
"""

import os
import sys
import socket
import subprocess
import psutil
import queue
from typing import List, Dict, Optional, Tuple
import threading
import time

class PortManager:
    """端口管理核心类"""
    
    def __init__(self):
        self.used_ports = []
        self.port_processes = {}
    
    def get_used_ports(self) -> List[Dict]:
        """获取系统中所有已使用的端口"""
        used_ports = []
        
        try:
            # 获取所有网络连接
            for conn in psutil.net_connections():
                if conn.status == 'LISTEN':
                    port_info = {
                        'port': conn.laddr.port,
                        'pid': conn.pid,
                        'status': conn.status,
                        'local_address': f"{conn.laddr.ip}:{conn.laddr.port}",
                        'remote_address': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A",
                        'process_name': "Unknown"
                    }
                    
                    # 获取进程名称
                    if conn.pid:
                        try:
                            process = psutil.Process(conn.pid)
                            port_info['process_name'] = process.name()
                            port_info['process_path'] = process.exe()
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    used_ports.append(port_info)
            
            # 按端口号排序
            used_ports.sort(key=lambda x: x['port'])
            return used_ports
            
        except Exception as e:
            print(f"获取端口信息时出错: {e}")
            return []
    
    def get_process_by_port(self, port: int) -> Optional[Dict]:
        """根据端口号查询占用进程"""
        try:
            for conn in psutil.net_connections():
                if conn.laddr.port == port and conn.status == 'LISTEN':
                    if conn.pid:
                        try:
                            process = psutil.Process(conn.pid)
                            try:
                                cmdline = ' '.join(process.cmdline())
                            except (psutil.NoSuchProcess, psutil.AccessDenied, Exception):
                                cmdline = "N/A"
                            return {
                                'pid': conn.pid,
                                'name': process.name(),
                                'exe': process.exe(),
                                'create_time': process.create_time(),
                                'cmdline': cmdline,
                                'status': process.status(),
                                'cpu_percent': process.cpu_percent(),
                                'memory_percent': process.memory_percent(),
                                'memory_info': process.memory_info()
                            }
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            return {'pid': conn.pid, 'name': 'Access Denied'}
            return None
        except Exception as e:
            print(f"查询端口 {port} 进程时出错: {e}")
            return None
    
    def kill_process_by_port(self, port: int) -> bool:
        """根据端口号杀死占用进程"""
        try:
            for conn in psutil.net_connections():
                if conn.laddr.port == port and conn.status == 'LISTEN':
                    if conn.pid:
                        try:
                            process = psutil.Process(conn.pid)
                            process.terminate()
                            # 等待进程结束
                            try:
                                process.wait(timeout=3)
                                return True
                            except psutil.TimeoutExpired:
                                # 如果正常终止失败，强制杀死
                                process.kill()
                                return True
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            return False
            return False
        except Exception as e:
            print(f"杀死端口 {port} 进程时出错: {e}")
            return False
    
    def is_port_available(self, port: int) -> bool:
        """检查端口是否可用"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                result = s.connect_ex(('localhost', port))
                return result != 0
        except:
            return False
    
    def scan_port_range(self, start_port: int, end_port: int, callback=None, max_threads=200) -> List[int]:
        """扫描端口范围内的可用端口 - 优化版本"""
        available_ports = []
        lock = threading.Lock()
        
        def scan_port(port):
            try:
                # 使用更快的连接测试方法
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.1)  # 减少超时时间
                result = sock.connect_ex(('127.0.0.1', port))
                sock.close()
                
                is_available = result != 0
                
                if is_available:
                    with lock:
                        available_ports.append(port)
                
                if callback:
                    callback(port, is_available)
            except:
                # 忽略连接错误，视为端口不可用
                if callback:
                    callback(port, False)
        
        # 使用线程池模式，提高并发效率
        def worker(port_queue):
            while True:
                try:
                    port = port_queue.get_nowait()
                    scan_port(port)
                    port_queue.task_done()
                except:
                    break
        
        # 创建端口队列
        port_queue = queue.Queue()
        for port in range(start_port, end_port + 1):
            port_queue.put(port)
        
        # 创建并启动工作线程
        threads = []
        for _ in range(min(max_threads, end_port - start_port + 1)):
            thread = threading.Thread(target=worker, args=(port_queue,))
            thread.daemon = True
            thread.start()
            threads.append(thread)
        
        # 等待所有端口扫描完成
        port_queue.join()
        
        return available_ports
    
    def get_used_ports_fast(self) -> List[Dict]:
        """快速获取已使用的端口 - 优化版本"""
        used_ports = []
        
        try:
            # 使用psutil的高效方法获取所有连接
            connections = psutil.net_connections(kind='inet')
            
            # 预先获取所有进程信息，减少重复查询
            process_cache = {}
            
            for conn in connections:
                if conn.status == 'LISTEN':
                    port_info = {
                        'port': conn.laddr.port,
                        'pid': conn.pid,
                        'status': conn.status,
                        'local_address': f"{conn.laddr.ip}:{conn.laddr.port}",
                        'remote_address': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A",
                        'process_name': "Unknown"
                    }
                    
                    # 使用缓存获取进程信息
                    if conn.pid and conn.pid not in process_cache:
                        try:
                            process = psutil.Process(conn.pid)
                            process_cache[conn.pid] = {
                                'name': process.name(),
                                'exe': process.exe()
                            }
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            process_cache[conn.pid] = {
                                'name': 'Access Denied',
                                'exe': 'N/A'
                            }
                    
                    if conn.pid in process_cache:
                        port_info['process_name'] = process_cache[conn.pid]['name']
                        port_info['process_path'] = process_cache[conn.pid]['exe']
                    
                    used_ports.append(port_info)
            
            # 按端口号排序
            used_ports.sort(key=lambda x: x['port'])
            return used_ports
            
        except Exception as e:
            print(f"获取端口信息时出错: {e}")
            return []


if __name__ == "__main__":
    # 测试代码
    pm = PortManager()
    print("正在获取已使用的端口...")
    ports = pm.get_used_ports()
    
    if ports:
        print(f"发现 {len(ports)} 个正在使用的端口:")
        for port in ports[:10]:  # 只显示前10个
            print(f"端口 {port['port']}: {port['process_name']} (PID: {port['pid']})")
    else:
        print("未发现正在使用的端口或获取失败")

    result = pm.get_process_by_port(3306) # 3306  # 30194
    print(result)
    
    pass