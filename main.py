#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统端口管理工具 - 主启动文件
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# 判断是否为 PyInstaller 打包后的运行环境
IS_FROZEN = getattr(sys, "frozen", False)

# 添加当前目录到Python路径（打包后资源已由 PyInstaller 管理，无需处理）
if not IS_FROZEN:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def resource_path(relative_path):
    """获取资源的绝对路径，兼容源码运行和 PyInstaller 打包运行（三平台）"""
    if IS_FROZEN:
        # onefile: sys._MEIPASS；onedir: exe 所在目录
        base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
        # macOS .app 包内资源位于 Contents/Resources
        if sys.platform == "darwin" and os.path.exists(
            os.path.join(base, "..", "Resources")
        ):
            base = os.path.join(base, "..", "Resources")
    else:
        # 源码运行时，以本文件所在目录为根，图标位于其下的 assets/
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative_path)


def set_window_icon(root):
    """设置窗口图标，按平台选用不同格式的资源"""
    try:
        if sys.platform == "win32":
            icon = resource_path(os.path.join("assets", "icon.ico"))
            if os.path.exists(icon):
                root.iconbitmap(icon)
        else:
            # Linux / macOS 使用 PNG，Tk 8.6+ 支持 iconphoto
            icon = resource_path(os.path.join("assets", "icon.png"))
            if os.path.exists(icon):
                root.iconphoto(True, tk.PhotoImage(file=icon))
    except Exception:
        # 图标失败不影响程序可用性
        pass

try:
    from port_gui import PortManagerGUI
    from i18n import t
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保所有必需的文件都在同一目录下")
    sys.exit(1)

def check_dependencies():
    """检查依赖项（打包后依赖已内置，直接跳过）"""
    if IS_FROZEN:
        return True

    missing_deps = []
    
    try:
        import psutil
    except ImportError:
        missing_deps.append("psutil")
    
    try:
        import sv_ttk
    except ImportError:
        missing_deps.append("sv-ttk")
    
    if missing_deps:
        # 依赖缺失时 i18n 自身可能不可用，这里保持中英双语硬编码
        messagebox.showerror(
            "缺少依赖项 / Missing dependencies",
            "缺少以下必需的 Python 包 / Missing required packages:\n"
            f"{', '.join(missing_deps)}\n\n"
            "请使用以下命令安装 / Install with:\n"
            f"pip install {' '.join(missing_deps)}"
        )
        return False
    
    return True

def main():
    """主函数"""
    # 检查依赖项
    if not check_dependencies():
        return
    
    # 创建主窗口
    root = tk.Tk()
    
    # 设置窗口图标（按平台选择 .ico 或 .png）
    set_window_icon(root)
    
    # 创建应用实例
    app = PortManagerGUI(root)
    
    # 设置窗口关闭事件（使用当前界面语言）
    def on_closing():
        if messagebox.askokcancel(t("exit"), t("confirm_exit")):
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # 启动主循环
    root.mainloop()

if __name__ == "__main__":
    main()