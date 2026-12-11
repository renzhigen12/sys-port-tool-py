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
from i18n import t, set_language, get_language, LANGUAGE_NAMES
try:
    import sv_ttk
except ImportError:
    sv_ttk = None


class PortManagerGUI:
    """端口管理工具GUI类"""
    
    def __init__(self, root):
        self.root = root
        self.root.title(t("app_title"))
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
    
    def on_language_change(self, event=None):
        """切换语言：保存选择后重建界面"""
        selected = self.language_var.get()
        # 反查语言代码
        code = next((k for k, v in LANGUAGE_NAMES.items() if v == selected), None)
        if code is None or not set_language(code):
            return
        self.rebuild_ui()

    def rebuild_ui(self):
        """按当前语言重新构建整个界面，保留已加载的数据"""
        # 记住当前选中的标签页和表内数据，重建后还原
        try:
            current_tab = self.notebook.index(self.notebook.select())
        except Exception:
            current_tab = 0

        saved_rows = []
        try:
            for item in self.port_tree.get_children():
                saved_rows.append(self.port_tree.item(item, "values"))
        except Exception:
            saved_rows = []

        for child in self.root.winfo_children():
            child.destroy()

        self.root.title(t("app_title"))
        self.create_widgets()

        # 还原标签页
        try:
            if current_tab < len(self.notebook.tabs()):
                self.notebook.select(current_tab)
        except Exception:
            pass

        # 还原表格数据（列顺序与新语言一致）
        if saved_rows:
            for row in saved_rows:
                self.port_tree.insert("", tk.END, values=row)

        self.status_var.set(t("ready"))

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
        self.title_label = ttk.Label(main_frame, text=t("app_title"), style="Title.TLabel")
        self.title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # 操作按钮框架
        button_frame = ttk.Frame(main_frame, style="Card.TFrame")
        button_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))

        # 刷新按钮
        self.refresh_btn = ttk.Button(button_frame, text=t("refresh_ports"), command=self.refresh_ports, style="Action.TButton")
        self.refresh_btn.pack(side=tk.LEFT, padx=(0, 10))

        # 查询端口框架
        query_frame = ttk.Frame(button_frame)
        query_frame.pack(side=tk.LEFT, padx=(0, 10))

        self.query_label = ttk.Label(query_frame, text=t("query_port_label"))
        self.query_label.pack(side=tk.LEFT)
        self.port_entry = ttk.Entry(query_frame, width=10)
        self.port_entry.pack(side=tk.LEFT, padx=(5, 5))
        self.port_entry.bind('<Return>', lambda e: self.query_port())

        self.query_btn = ttk.Button(query_frame, text=t("query"), command=self.query_port, style="Action.TButton")
        self.query_btn.pack(side=tk.LEFT)

        # 杀死进程按钮
        self.kill_btn = ttk.Button(button_frame, text=t("kill_selected"), command=self.kill_selected_process, style="Action.TButton")
        self.kill_btn.pack(side=tk.LEFT, padx=(0, 10))

        # 语言选择下拉框
        self.language_frame = ttk.Frame(button_frame)
        self.language_frame.pack(side=tk.RIGHT, padx=(10, 10))
        self.language_label = ttk.Label(self.language_frame, text=t("language") + ":")
        self.language_label.pack(side=tk.LEFT, padx=(0, 5))
        self.language_var = tk.StringVar(value=LANGUAGE_NAMES[get_language()])
        self.language_combo = ttk.Combobox(
            self.language_frame,
            textvariable=self.language_var,
            values=[LANGUAGE_NAMES[k] for k in LANGUAGE_NAMES],
            state="readonly",
            width=9,
        )
        self.language_combo.pack(side=tk.LEFT)
        self.language_combo.bind("<<ComboboxSelected>>", self.on_language_change)

        # 状态标签
        self.status_var = tk.StringVar(value=t("ready"))
        self.status_label = ttk.Label(button_frame, textvariable=self.status_var)
        self.status_label.pack(side=tk.RIGHT, padx=(0, 10))
        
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
        self.notebook.add(port_frame, text=t("tab_port_list"))

        # 列标识用固定 key，标题按当前语言渲染，避免切换语言后取不到列
        columns = ('port', 'process', 'pid', 'status', 'local', 'remote')
        headings = {
            'port': t("col_port"),
            'process': t("col_process"),
            'pid': t("col_pid"),
            'status': t("col_status"),
            'local': t("col_local"),
            'remote': t("col_remote"),
        }
        self.port_tree = ttk.Treeview(port_frame, columns=columns, show='headings', height=15)

        # 设置列标题和宽度
        for col in columns:
            self.port_tree.heading(col, text=headings[col])
            if col in ('port', 'pid'):
                self.port_tree.column(col, width=80, anchor=tk.CENTER)
            elif col == 'status':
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
        self.notebook.add(scan_frame, text=t("tab_port_scan"))
        
        # 扫描设置框架
        settings_frame = ttk.LabelFrame(scan_frame, text=t("scan_settings"), padding="10")
        settings_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 端口范围设置
        range_frame = ttk.Frame(settings_frame)
        range_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(range_frame, text=t("port_range")).pack(side=tk.LEFT)
        ttk.Label(range_frame, text=t("range_from")).pack(side=tk.LEFT, padx=(10, 5))
        self.start_port_entry = ttk.Entry(range_frame, width=8)
        self.start_port_entry.insert(0, "1")
        self.start_port_entry.pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(range_frame, text=t("range_to")).pack(side=tk.LEFT, padx=(5, 5))
        self.end_port_entry = ttk.Entry(range_frame, width=8)
        self.end_port_entry.insert(0, "1000")
        self.end_port_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # 扫描按钮
        self.scan_btn = ttk.Button(range_frame, text=t("start_scan"), command=self.start_port_scan, style="Action.TButton")
        self.scan_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(settings_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(10, 0))
        
        # 结果显示区域
        result_frame = ttk.LabelFrame(scan_frame, text=t("scan_results"), padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 结果文本框
        self.scan_result_text = scrolledtext.ScrolledText(result_frame, height=15, state=tk.DISABLED)
        self.scan_result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_process_detail_tab(self):
        """创建进程详情标签页"""
        detail_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(detail_frame, text=t("tab_process_detail"))
        
        # 进程信息显示区域
        info_frame = ttk.LabelFrame(detail_frame, text=t("process_info"), padding="10")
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
            text=t("kill_port_process"),
            command=self.kill_process_from_detail,
            state=tk.DISABLED,
            style="Action.TButton"
        )
        self.kill_process_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 当前查询的端口标签
        self.current_port_var = tk.StringVar(value=t("current_port").format("-"))
        self.current_port_label = ttk.Label(button_frame, textvariable=self.current_port_var)
        self.current_port_label.pack(side=tk.LEFT)
        
        # 存储当前查询的进程信息
        self.current_process = None
    
    def refresh_ports(self):
        """刷新端口列表"""
        self.status_var.set(t("refreshing"))
        self.refresh_btn.config(state=tk.DISABLED)
        
        def refresh_thread():
            try:
                ports = self.port_manager.get_used_ports()
                
                # 在主线程中更新UI
                self.root.after(0, self.update_port_tree, ports)
                self.root.after(0, lambda: self.status_var.set(t("found_ports", n=len(ports))))
                
            except Exception as e:
                self.root.after(0, lambda: self.status_var.set(t("refresh_failed", error=str(e))))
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
            messagebox.showwarning(t("warning"), t("enter_port"))
            return
        
        try:
            port = int(port_str)
            if port < 1 or port > 65535:
                raise ValueError("1-65535")
        except ValueError as e:
            messagebox.showerror(t("error"), t("invalid_port", error=str(e)))
            return
        
        self.status_var.set(t("querying_port", port=port))
        
        def query_thread():
            try:
                process = self.port_manager.get_process_by_port(port)
                
                if process:
                    self.root.after(0, self.show_process_detail, process)
                    self.root.after(0, lambda: self.status_var.set(t("port_occupied", port=port)))
                else:
                    # 如果端口未被占用，清空进程详情并禁用杀死按钮
                    self.root.after(0, self.clear_process_detail)
                    self.root.after(0, lambda: messagebox.showinfo(t("query_result"), t("port_free", port=port)))
                    self.root.after(0, lambda: self.status_var.set(t("port_free", port=port)))
                    
            except Exception as e:
                self.root.after(0, lambda: self.status_var.set(t("query_failed", error=str(e))))
        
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
        
        detail_text = (
            "{pid}: {pid_v}\n"
            "{name}: {name_v}\n"
            "{exe}: {exe_v}\n"
            "{cmdline}: {cmdline_v}\n"
            "{status}: {status_v}\n"
            "CPU%: {cpu_v}%\n"
            "{memory}: {mem_v}%\n"
            "{created}: {created_v}\n"
        ).format(
            pid=t("info_pid"), pid_v=process['pid'],
            name=t("info_name"), name_v=process['name'],
            exe=t("info_exe"), exe_v=process.get('exe', 'N/A'),
            cmdline=t("info_cmdline"), cmdline_v=process.get('cmdline', 'N/A'),
            status=t("info_status"), status_v=process.get('status', 'N/A'),
            cpu_v=process.get('cpu_percent', 'N/A'),
            memory=t("info_memory"), mem_v=process.get('memory_percent', 'N/A'),
            created=t("info_create_time"),
            created_v=datetime.fromtimestamp(process.get('create_time', 0)).strftime('%Y-%m-%d %H:%M:%S'),
        )

        if 'memory_info' in process:
            mem_info = process['memory_info']
            detail_text += (
                "\n{}:\n"
                "  RSS: {:.2f} MB\n"
                "  VMS: {:.2f} MB\n"
            ).format(t("info_memory"), mem_info.rss / 1024 / 1024, mem_info.vms / 1024 / 1024)

        self.process_detail_text.insert(tk.END, detail_text)
        self.process_detail_text.config(state=tk.DISABLED)

        # 更新当前端口显示
        port = self.port_entry.get().strip()
        if port:
            self.current_port_var.set(t("current_port").format(port))
        else:
            self.current_port_var.set(t("port_unspecified"))
        
        # 启用杀死进程按钮
        self.kill_process_btn.config(state=tk.NORMAL)
    
    def kill_selected_process(self):
        """杀死选中的进程"""
        selection = self.port_tree.selection()
        if not selection:
            messagebox.showwarning(t("warning"), t("select_port_first"))
            return
        
        item = self.port_tree.item(selection[0])
        values = item['values']
        port = values[0]
        pid = values[2]
        process_name = values[1]
        
        if pid == 'N/A':
            messagebox.showerror(t("error"), t("cannot_get_pid"))
            return
        
        # 确认对话框
        result = messagebox.askyesno(
            t("kill_confirm_title"),
            t("confirm_kill", name=process_name, pid=pid, port=port),
        )
        
        if result:
            self.status_var.set(t("killing_process", pid=pid))
            
            def kill_thread():
                try:
                    success = self.port_manager.kill_process_by_port(port)
                    
                    if success:
                        self.root.after(0, lambda: self.status_var.set(t("kill_success", pid=pid)))
                        self.root.after(0, lambda: messagebox.showinfo(t("success"), t("killed_ok", pid=pid)))
                        # 刷新端口列表
                        self.root.after(1000, self.refresh_ports)
                    else:
                        self.root.after(0, lambda: self.status_var.set(t("kill_failed", pid=pid)))
                        self.root.after(0, lambda: messagebox.showerror(t("failed"), t("kill_permission_denied", pid=pid)))
                        
                except Exception as e:
                    self.root.after(0, lambda: self.status_var.set(t("kill_error", error=str(e))))
                    self.root.after(0, lambda: messagebox.showerror(t("error"), t("kill_error_detail", error=str(e))))
            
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
                raise ValueError(t("invalid_range", error=""))

            # 限制扫描范围，避免过大的范围导致性能问题
            if end_port - start_port > 5000:
                result = messagebox.askyesno(
                    t("warning"),
                    t("confirm_scan", start=start_port, end=end_port, count=end_port - start_port + 1),
                )
                if not result:
                    return
            
        except ValueError as e:
            messagebox.showerror(t("error"), t("invalid_range", error=str(e)))
            return
        
        self.scan_btn.config(state=tk.DISABLED)
        self.progress_var.set(0)
        
        # 清空结果文本框
        self.scan_result_text.config(state=tk.NORMAL)
        self.scan_result_text.delete(1.0, tk.END)
        self.scan_result_text.insert(tk.END, t("scan_starting", start=start_port, end=end_port) + "\n")
        self.scan_result_text.insert(tk.END, t("scan_multithread") + "\n\n")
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
                self.root.after(0, self.add_scan_result, t("scan_summary_done", duration=scan_duration) + "\n")
                self.root.after(0, self.add_scan_result, t("scan_total", n=total) + "\n")
                self.root.after(0, self.add_scan_result, t("scan_available_count", n=len(available_ports)) + "\n")
                self.root.after(0, self.add_scan_result, t("scan_busy_count", n=len(busy_ports)) + "\n")

                # 显示前20个可用端口
                if available_ports:
                    self.root.after(0, self.add_scan_result, t("scan_top_available", ports=', '.join(map(str, available_ports[:20]))))
                    if len(available_ports) > 20:
                        self.root.after(0, self.add_scan_result, t("scan_more", n=len(available_ports)))

                # 显示前20个占用端口
                if busy_ports:
                    self.root.after(0, self.add_scan_result, t("scan_top_busy", ports=', '.join(map(str, busy_ports[:20]))))
                    if len(busy_ports) > 20:
                        self.root.after(0, self.add_scan_result, t("scan_more", n=len(busy_ports)))
                
                self.root.after(0, lambda: self.status_var.set(t("scan_done", duration=scan_duration)))
                
            except Exception as e:
                self.root.after(0, lambda: self.add_scan_result, t("scan_error", error=str(e)) + "\n")
                self.root.after(0, lambda: self.status_var.set(t("scan_failed", error=str(e))))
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
        self.process_detail_text.insert(tk.END, t("no_process_found"))
        self.process_detail_text.config(state=tk.DISABLED)
        
        # 禁用杀死进程按钮
        self.kill_process_btn.config(state=tk.DISABLED)
        
        # 更新当前端口显示
        port = self.port_entry.get().strip()
        if port:
            self.current_port_var.set(t("current_port").format(port))
        else:
            self.current_port_var.set(t("port_unspecified"))
        
        # 清空当前进程信息
        self.current_process = None
    
    def kill_process_from_detail(self):
        """从进程详情页面杀死进程"""
        if not self.current_process:
            messagebox.showerror(t("error"), t("no_process_to_kill"))
            return
        
        port = self.port_entry.get().strip()
        if not port:
            messagebox.showerror(t("error"), t("no_port_input"))
            return
        
        try:
            port = int(port)
        except ValueError:
            messagebox.showerror(t("error"), t("invalid_port_short"))
            return
        
        process = self.current_process
        process_name = process.get('name', 'Unknown')
        pid = process.get('pid', 'Unknown')
        
        # 确认对话框
        result = messagebox.askyesno(
            t("kill_confirm_title"),
            t("confirm_kill", name=process_name, pid=pid, port=port),
        )
        
        if result:
            self.status_var.set(t("detail_killing", pid=pid))
            self.kill_process_btn.config(state=tk.DISABLED)
            
            def kill_thread():
                try:
                    success = self.port_manager.kill_process_by_port(port)
                    
                    if success:
                        self.root.after(0, lambda: self.status_var.set(t("detail_kill_success", pid=pid)))
                        self.root.after(0, lambda: messagebox.showinfo(t("success"), t("detail_killed_ok", pid=pid)))
                        # 清空进程详情
                        self.root.after(1000, self.clear_process_detail)
                        # 刷新端口列表
                        self.root.after(1500, self.refresh_ports)
                    else:
                        self.root.after(0, lambda: self.status_var.set(t("detail_kill_failed", pid=pid)))
                        self.root.after(0, lambda: messagebox.showerror(t("failed"), t("detail_kill_denied", pid=pid)))
                        # 重新启用按钮
                        self.root.after(0, lambda: self.kill_process_btn.config(state=tk.NORMAL))
                        
                except Exception as e:
                    self.root.after(0, lambda: self.status_var.set(t("detail_kill_error", error=str(e))))
                    self.root.after(0, lambda: messagebox.showerror(t("error"), t("detail_kill_error", error=str(e))))
                    # 重新启用按钮
                    self.root.after(0, lambda: self.kill_process_btn.config(state=tk.NORMAL))
            
            threading.Thread(target=kill_thread, daemon=True).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = PortManagerGUI(root)
    root.mainloop()