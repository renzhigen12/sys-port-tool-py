#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
兼容性检查：验证源码在目标 Python 版本下能正常导入并构建界面。

不打包、不写产物，只做三件事：
1. 按官方最低支持版本检查解释器版本
2. 导入全部模块，暴露出语法/API 不兼容问题
3. 真实创建一个 Tk 窗口（headless 环境下跳过），验证 GUI 能初始化

用法:
    python tests/check_compat.py

退出码 0 表示通过，非 0 表示存在兼容性问题。
"""

import importlib
import os
import sys
import traceback

# 本脚本位于 tests/，项目根目录是它的上一级
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# README 中声明的最低支持版本，两者必须一致
MIN_PYTHON = (3, 9)

failures = []


def check_python_version():
    cur = sys.version_info[:2]
    status = "OK" if cur >= MIN_PYTHON else "FAIL"
    print("[{}] Python {}.{} (最低要求 {}.{})".format(
        status, cur[0], cur[1], MIN_PYTHON[0], MIN_PYTHON[1]))
    if cur < MIN_PYTHON:
        failures.append("Python 版本低于最低要求")


def check_imports():
    """导入项目模块，检查语法和运行时 API 兼容性"""
    modules = ["port_manager", "port_gui", "main"]
    for name in modules:
        try:
            importlib.import_module(name)
            print("[OK]   import {}".format(name))
        except Exception:
            print("[FAIL] import {}".format(name))
            traceback.print_exc()
            failures.append("import {} 失败".format(name))


def check_gui_init():
    """实际创建窗口，验证 tkinter 和 sv-ttk 主题可正常加载"""
    try:
        import tkinter as tk
    except Exception as e:
        print("[SKIP] tkinter 不可用: {}".format(e))
        return

    try:
        root = tk.Tk()
    except Exception as e:
        # 无显示环境（CI 的 Linux runner）属于正常情况，不算失败
        print("[SKIP] 无法创建窗口（可能无显示环境）: {}".format(e))
        return

    try:
        from port_gui import PortManagerGUI

        # 屏蔽主循环阻塞：只构建控件树，不进入事件循环
        app = PortManagerGUI(root)
        widget_count = len(root.winfo_children())
        print("[OK]   GUI 初始化成功（顶层控件 {} 个）".format(widget_count))
        del app
    except Exception:
        print("[FAIL] GUI 初始化失败")
        traceback.print_exc()
        failures.append("GUI 初始化失败")
    finally:
        try:
            root.destroy()
        except Exception:
            pass


def check_dependencies():
    for pkg, import_name in [("psutil", "psutil"), ("sv-ttk", "sv_ttk")]:
        try:
            mod = importlib.import_module(import_name)
            ver = getattr(mod, "__version__", "?")
            print("[OK]   {} {}".format(pkg, ver))
        except ImportError:
            print("[FAIL] 缺少依赖 {}".format(pkg))
            failures.append("缺少依赖 {}".format(pkg))


def main():
    print("=" * 56)
    print("兼容性检查 / Compatibility check")
    print("=" * 56)

    check_python_version()
    check_dependencies()
    check_imports()
    check_gui_init()

    print("-" * 56)
    if failures:
        print("结果: FAIL ({} 项问题)".format(len(failures)))
        for f in failures:
            print("  - {}".format(f))
        return 1

    print("结果: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())