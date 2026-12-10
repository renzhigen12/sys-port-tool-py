#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
端口管理工具GUI界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
from datetime import datetime
from port_manager import PortManager
try:
    import sv_ttk
except ImportError:
    sv_ttk = None


class PortManagerGUI:
    """端口管理工具GUI类"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("系统端口管理工具")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # 应用 sv_ttk 主题
        if sv_ttk:
            try:
                sv_ttk.set_theme("dark")
            except Exception:
                try:
                    sv_ttk.set_theme("light")
                except Exception:
                    # 如果 sv_ttk 主题设置失败，使用默认主题
                    pass
        
        # 设置样式
        self.style = ttk.Style()
        if not sv_ttk:
            # 如果没有 sv_ttk，使用默认主题
            self.style.theme_use('clam')
        
        # 自定义样式
        self.configure_styles()
        
        # 创建端口管理器实例
        self.port_manager = PortManager()
        
        # 创建界面
        self.create_widgets()
        
        # 初始化加载端口数据
        self.refresh_ports()
    
    def configure_styles(self):
        """配置自定义样式"""
        # 配置标题样式
        self.style.configure("Title.TLabel", font=("Microsoft YaHei", 16, "bold"))
        
        # 配置按钮样式
        self.style.configure("Action.TButton", font=("Microsoft YaHei", 9), foreground="#87CEFA", background="#B0C4DE")
        
        # 配置 Treeview 样式
        self.style.configure("Treeview", rowheight=25)
        self.style.configure("Treeview.Heading", font=("Microsoft YaHei", 10, "bold"))
        
        # 配置 Notebook 样式
        self.style.configure("TNotebook", tabposition="n")
        self.style.configure("TNotebook.Tab", padding=[20, 10])
        
        # 配置 Frame 样式
        self.style.configure("Card.TFrame", relief="raised", borderwidth=1)
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="系统端口管理工具", style="Title.TLabel")
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 操作按钮框架
        button_frame = ttk.Frame(main_frame, style="Card.TFrame")
        button_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 刷新按钮
        self.refresh_btn = ttk.Button(button_frame, text="刷新端口列表", command=self.refresh_ports, style="Action.TButton")
        self.refresh_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 查询端口框架
        query_frame = ttk.Frame(button_frame)
        query_frame.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Label(query_frame, text="查询端口:").pack(side=tk.LEFT)
        self.port_entry = ttk.Entry(query_frame, width=10)
        self.port_entry.pack(side=tk.LEFT, padx=(5, 5))
        self.port_entry.bind('<Return>', lambda e: self.query_port())
        
        query_btn = ttk.Button(query_frame, text="查询", command=self.query_port, style="Action.TButton")
        query_btn.pack(side=tk.LEFT)
        
        # 杀死进程按钮
        self.kill_btn = ttk.Button(button_frame, text="杀死选中进程", command=self.kill_selected_process, style="Action.TButton")
        self.kill_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 状态标签
        self.status_var = tk.StringVar(value="就绪")
        self.status_label = ttk.Label(button_frame, textvariable=self.status_var)
        self.status_label.pack(side=tk.RIGHT)
        
        # 创建Notebook用于多标签页
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # 端口列表标签页
        self.create_port_list_tab()
        
        # 端口扫描标签页
        self.create_port_scan_tab()
        
        # 进程详情标签页
        self.create_process_detail_tab()
    
    def create_port_list_tab(self):
        """创建端口列表标签页"""
        port_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(port_frame, text="端口列表")
        
        # 创建Treeview
        columns = ('端口', '进程名', 'PID', '状态', '本地地址', '远程地址')
        self.port_tree = ttk.Treeview(port_frame, columns=columns, show='headings', height=15)
        
        # 设置列标题和宽度
        for col in columns:
            self.port_tree.heading(col, text=col)
            if col == '端口':
                self.port_tree.column(col, width=80, anchor=tk.CENTER)
            elif col == 'PID':
                self.port_tree.column(col, width=80, anchor=tk.CENTER)
            elif col == '状态':
                self.port_tree.column(col, width=100, anchor=tk.CENTER)
            else:
                self.port_tree.column(col, width=150)
        
        # 添加滚动条
        port_scrollbar = ttk.Scrollbar(port_frame, orient=tk.VERTICAL, command=self.port_tree.yview)
        self.port_tree.configure(yscrollcommand=port_scrollbar.set)
        
        # 布局
        self.port_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        port_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 配置网格权重
        port_frame.columnconfigure(0, weight=1)
        port_frame.rowconfigure(0, weight=1)
        
        # 绑定双击事件
        self.port_tree.bind('<Double-1>', self.on_port_double_click)
    
    def create_port_scan_tab(self):
        """创建端口扫描标签页"""
        scan_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(scan_frame, text="端口扫描")
        
        # 扫描设置框架
        settings_frame = ttk.LabelFrame(scan_frame, text="扫描设置", padding="10")
        settings_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 端口范围设置
        range_frame = ttk.Frame(settings_frame)
        range_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(range_frame, text="端口范围:").pack(side=tk.LEFT)
        ttk.Label(range_frame, text="从").pack(side=tk.LEFT, padx=(10, 5))
        self.start_port_entry = ttk.Entry(range_frame, width=8)
        self.start_port_entry.insert(0, "1")
        self.start_port_entry.pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(range_frame, text="到").pack(side=tk.LEFT, padx=(5, 5))
        self.end_port_entry = ttk.Entry(range_frame, width=8)
        self.end_port_entry.insert(0, "1000")
        self.end_port_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # 扫描按钮
        self.scan_btn = ttk.Button(range_frame, text="开始扫描", command=self.start_port_scan, style="Action.TButton")
        self.scan_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(settings_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(10, 0))
        
        # 结果显示区域
        result_frame = ttk.LabelFrame(scan_frame, text="扫描结果", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 结果文本框
        self.scan_result_text = scrolledtext.ScrolledText(result_frame, height=15, state=tk.DISABLED)
        self.scan_result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_process_detail_tab(self):
        """创建进程详情标签页"""
        detail_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(detail_frame, text="进程详情")
        
        # 进程信息显示区域
        info_frame = ttk.LabelFrame(detail_frame, text="进程信息", padding="10")
        info_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建进程详情文本框
        self.process_detail_text = scrolledtext.ScrolledText(info_frame, height=15, state=tk.DISABLED)
        self.process_detail_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 操作按钮区域
        button_frame = ttk.Frame(info_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # 杀死进程按钮
        self.kill_process_btn = ttk.Button(
            button_frame,
            text="杀死该端口的进程",
            command=self.kill_process_from_detail,
            state=tk.DISABLED,
            style="Action.TButton"
        )
        self.kill_process_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 当前查询的端口标签
        self.current_port_var = tk.StringVar(value="未查询端口")
        self.current_port_label = ttk.Label(button_frame, textvariable=self.current_port_var)
        self.current_port_label.pack(side=tk.LEFT)
        
        # 存储当前查询的进程信息
        self.current_process = None
    
    def refresh_ports(self):
        """刷新端口列表"""
        self.status_var.set("正在刷新端口列表...")
        self.refresh_btn.config(state=tk.DISABLED)
        
        def refresh_thread():
            try:
                ports = self.port_manager.get_used_ports()
                
                # 在主线程中更新UI
                self.root.after(0, self.update_port_tree, ports)
                self.root.after(0, lambda: self.status_var.set(f"发现 {len(ports)} 个正在使用的端口"))
                
            except Exception as e:
                self.root.after(0, lambda: self.status_var.set(f"刷新失败: {str(e)}"))
            finally:
                self.root.after(0, lambda: self.refresh_btn.config(state=tk.NORMAL))
        
        threading.Thread(target=refresh_thread, daemon=True).start()
    
    def update_port_tree(self, ports):
        """更新端口树形列表"""
        # 清空现有数据
        for item in self.port_tree.get_children():
            self.port_tree.delete(item)
        
        # 添加新数据
        for port in ports:
            values = (
                port['port'],
                port['process_name'],
                port['pid'] if port['pid'] else 'N/A',
                port['status'],
                port['local_address'],
                port['remote_address']
            )
            self.port_tree.insert('', tk.END, values=values)
    
    def query_port(self):
        """查询指定端口"""
        port_str = self.port_entry.get().strip()
        if not port_str:
            messagebox.showwarning("警告", "请输入要查询的端口号")
            return
        
        try:
            port = int(port_str)
            if port < 1 or port > 65535:
                raise ValueError("端口号必须在1-65535之间")
        except ValueError as e:
            messagebox.showerror("错误", f"无效的端口号: {str(e)}")
            return
        
        self.status_var.set(f"正在查询端口 {port}...")
        
        def query_thread():
            try:
                process = self.port_manager.get_process_by_port(port)
                
                if process:
                    self.root.after(0, self.show_process_detail, process)
                    self.root.after(0, lambda: self.status_var.set(f"端口 {port} 被进程占用"))
                else:
                    # 如果端口未被占用，清空进程详情并禁用杀死按钮
                    self.root.after(0, self.clear_process_detail)
                    self.root.after(0, lambda: messagebox.showinfo("查询结果", f"端口 {port} 未被占用"))
                    self.root.after(0, lambda: self.status_var.set(f"端口 {port} 未被占用"))
                    
            except Exception as e:
                self.root.after(0, lambda: self.status_var.set(f"查询失败: {str(e)}"))
        
        threading.Thread(target=query_thread, daemon=True).start()
    
    def show_process_detail(self, process):
        """显示进程详情"""
        # 切换到进程详情标签页
        self.notebook.select(2)
        
        # 存储当前进程信息
        self.current_process = process
        
        # 更新进程详情文本
        self.process_detail_text.config(state=tk.NORMAL)
        self.process_detail_text.delete(1.0, tk.END)
        
        detail_text = f"""进程ID (PID): {process['pid']}
进程名称: {process['name']}
可执行文件路径: {process.get('exe', 'N/A')}
命令行参数: {process.get('cmdline', 'N/A')}
进程状态: {process.get('status', 'N/A')}
CPU使用率: {process.get('cpu_percent', 'N/A')}%
内存使用率: {process.get('memory_percent', 'N/A')}%
创建时间: {datetime.fromtimestamp(process.get('create_time', 0)).strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        if 'memory_info' in process:
            mem_info = process['memory_info']
            detail_text += f"""
内存信息:
  RSS (物理内存): {mem_info.rss / 1024 / 1024:.2f} MB
  VMS (虚拟内存): {mem_info.vms / 1024 / 1024:.2f} MB
"""
        
        self.process_detail_text.insert(tk.END, detail_text)
        self.process_detail_text.config(state=tk.DISABLED)
        
        # 更新当前端口显示
        port = self.port_entry.get().strip()
        if port:
            self.current_port_var.set(f"当前端口: {port}")
        else:
            self.current_port_var.set("未指定端口")
        
        # 启用杀死进程按钮
        self.kill_process_btn.config(state=tk.NORMAL)
    
    def kill_selected_process(self):
        """杀死选中的进程"""
        selection = self.port_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要杀死进程的端口")
            return
        
        item = self.port_tree.item(selection[0])
        values = item['values']
        port = values[0]
        pid = values[2]
        process_name = values[1]
        
        if pid == 'N/A':
            messagebox.showerror("错误", "无法获取进程ID")
            return
        
        # 确认对话框
        result = messagebox.askyesno(
            "确认",
            f"确定要杀死占用端口 {port} 的进程吗？\n\n"
            f"进程名: {process_name}\n"
            f"PID: {pid}\n\n"
            f"警告: 这可能会导致相关应用程序异常退出！"
        )
        
        if result:
            self.status_var.set(f"正在杀死进程 {pid}...")
            
            def kill_thread():
                try:
                    success = self.port_manager.kill_process_by_port(port)
                    
                    if success:
                        self.root.after(0, lambda: self.status_var.set(f"成功杀死进程 {pid}"))
                        self.root.after(0, lambda: messagebox.showinfo("成功", f"已成功杀死进程 {pid}"))
                        # 刷新端口列表
                        self.root.after(1000, self.refresh_ports)
                    else:
                        self.root.after(0, lambda: self.status_var.set(f"杀死进程 {pid} 失败"))
                        self.root.after(0, lambda: messagebox.showerror("失败", f"无法杀死进程 {pid}，可能权限不足"))
                        
                except Exception as e:
                    self.root.after(0, lambda: self.status_var.set(f"杀死进程失败: {str(e)}"))
                    self.root.after(0, lambda: messagebox.showerror("错误", f"杀死进程时出错: {str(e)}"))
            
            threading.Thread(target=kill_thread, daemon=True).start()
    
    def on_port_double_click(self, event):
        """端口列表双击事件"""
        selection = self.port_tree.selection()
        if selection:
            item = self.port_tree.item(selection[0])
            values = item['values']
            port = values[0]
            
            # 查询该端口的进程详情
            self.port_entry.delete(0, tk.END)
            self.port_entry.insert(0, str(port))
            self.query_port()
    
    def start_port_scan(self):
        """开始端口扫描 - 优化版本"""
        try:
            start_port = int(self.start_port_entry.get())
            end_port = int(self.end_port_entry.get())
            
            if start_port < 1 or end_port > 65535 or start_port > end_port:
                raise ValueError("端口范围无效")
            
            # 限制扫描范围，避免过大的范围导致性能问题
            if end_port - start_port > 5000:
                result = messagebox.askyesno(
                    "警告",
                    f"扫描范围较大({end_port - start_port + 1}个端口)，可能需要较长时间。\n是否继续？"
                )
                if not result:
                    return
            
        except ValueError as e:
            messagebox.showerror("错误", f"无效的端口范围: {str(e)}")
            return
        
        self.scan_btn.config(state=tk.DISABLED)
        self.progress_var.set(0)
        
        # 清空结果文本框
        self.scan_result_text.config(state=tk.NORMAL)
        self.scan_result_text.delete(1.0, tk.END)
        self.scan_result_text.insert(tk.END, f"正在快速扫描端口 {start_port}-{end_port}...\n")
        self.scan_result_text.insert(tk.END, f"使用多线程并发扫描，请稍候...\n\n")
        self.scan_result_text.config(state=tk.DISABLED)
        
        def scan_thread():
            try:
                start_time = time.time()
                scanned = 0
                total = end_port - start_port + 1
                available_ports = []
                busy_ports = []
                
                def scan_callback(port, is_available):
                    nonlocal scanned
                    scanned += 1
                    progress = (scanned / total) * 100
                    self.root.after(0, lambda p=progress: self.progress_var.set(p))
                    
                    if is_available:
                        available_ports.append(port)
                    else:
                        busy_ports.append(port)
                
                # 使用优化后的扫描方法，增加线程数
                self.port_manager.scan_port_range(start_port, end_port, scan_callback, max_threads=300)
                
                end_time = time.time()
                scan_duration = end_time - start_time
                
                # 显示扫描结果摘要
                self.root.after(0, self.add_scan_result, f"\n扫描完成！用时 {scan_duration:.2f} 秒\n")
                self.root.after(0, self.add_scan_result, f"总扫描端口数: {total}\n")
                self.root.after(0, self.add_scan_result, f"可用端口数: {len(available_ports)}\n")
                self.root.after(0, self.add_scan_result, f"占用端口数: {len(busy_ports)}\n")
                
                # 显示前20个可用端口
                if available_ports:
                    self.root.after(0, self.add_scan_result, f"\n前20个可用端口: {', '.join(map(str, available_ports[:20]))}")
                    if len(available_ports) > 20:
                        self.root.after(0, self.add_scan_result, f" ... (共{len(available_ports)}个)")
                
                # 显示前20个占用端口
                if busy_ports:
                    self.root.after(0, self.add_scan_result, f"\n前20个占用端口: {', '.join(map(str, busy_ports[:20]))}")
                    if len(busy_ports) > 20:
                        self.root.after(0, self.add_scan_result, f" ... (共{len(busy_ports)}个)")
                
                self.root.after(0, lambda: self.status_var.set(f"端口扫描完成 - 用时 {scan_duration:.2f}s"))
                
            except Exception as e:
                self.root.after(0, lambda: self.add_scan_result, f"\n扫描出错: {str(e)}\n")
                self.root.after(0, lambda: self.status_var.set(f"扫描失败: {str(e)}"))
            finally:
                self.root.after(0, lambda: self.scan_btn.config(state=tk.NORMAL))
        
        threading.Thread(target=scan_thread, daemon=True).start()
    
    def add_scan_result(self, text):
        """添加扫描结果"""
        self.scan_result_text.config(state=tk.NORMAL)
        self.scan_result_text.insert(tk.END, text)
        self.scan_result_text.see(tk.END)
        self.scan_result_text.config(state=tk.DISABLED)
    
    def clear_process_detail(self):
        """清空进程详情"""
        self.process_detail_text.config(state=tk.NORMAL)
        self.process_detail_text.delete(1.0, tk.END)
        self.process_detail_text.insert(tk.END, "端口未被占用或查询失败")
        self.process_detail_text.config(state=tk.DISABLED)
        
        # 禁用杀死进程按钮
        self.kill_process_btn.config(state=tk.DISABLED)
        
        # 更新当前端口显示
        port = self.port_entry.get().strip()
        if port:
            self.current_port_var.set(f"端口 {port}: 未被占用")
        else:
            self.current_port_var.set("未指定端口")
        
        # 清空当前进程信息
        self.current_process = None
    
    def kill_process_from_detail(self):
        """从进程详情页面杀死进程"""
        if not self.current_process:
            messagebox.showerror("错误", "没有可操作的进程")
            return
        
        port = self.port_entry.get().strip()
        if not port:
            messagebox.showerror("错误", "未指定端口号")
            return
        
        try:
            port = int(port)
        except ValueError:
            messagebox.showerror("错误", "无效的端口号")
            return
        
        process = self.current_process
        process_name = process.get('name', 'Unknown')
        pid = process.get('pid', 'Unknown')
        
        # 确认对话框
        result = messagebox.askyesno(
            "确认",
            f"确定要杀死占用端口 {port} 的进程吗？\n\n"
            f"进程名: {process_name}\n"
            f"PID: {pid}\n\n"
            f"警告: 这可能会导致相关应用程序异常退出！"
        )
        
        if result:
            self.status_var.set(f"正在杀死进程 {pid}...")
            self.kill_process_btn.config(state=tk.DISABLED)
            
            def kill_thread():
                try:
                    success = self.port_manager.kill_process_by_port(port)
                    
                    if success:
                        self.root.after(0, lambda: self.status_var.set(f"成功杀死进程 {pid}"))
                        self.root.after(0, lambda: messagebox.showinfo("成功", f"已成功杀死进程 {pid}"))
                        # 清空进程详情
                        self.root.after(1000, self.clear_process_detail)
                        # 刷新端口列表
                        self.root.after(1500, self.refresh_ports)
                    else:
                        self.root.after(0, lambda: self.status_var.set(f"杀死进程 {pid} 失败"))
                        self.root.after(0, lambda: messagebox.showerror("失败", f"无法杀死进程 {pid}，可能权限不足"))
                        # 重新启用按钮
                        self.root.after(0, lambda: self.kill_process_btn.config(state=tk.NORMAL))
                        
                except Exception as e:
                    self.root.after(0, lambda: self.status_var.set(f"杀死进程失败: {str(e)}"))
                    self.root.after(0, lambda: messagebox.showerror("错误", f"杀死进程时出错: {str(e)}"))
                    # 重新启用按钮
                    self.root.after(0, lambda: self.kill_process_btn.config(state=tk.NORMAL))
            
            threading.Thread(target=kill_thread, daemon=True).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = PortManagerGUI(root)
    root.mainloop()