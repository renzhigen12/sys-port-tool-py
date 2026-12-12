#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建独立发行版（Windows / Linux / macOS）

用法（项目根目录）:
    python scripts/build.py

产物:
    Windows : dist/PortTool/  + dist/PortTool-v*-win64-*.zip
    Linux   : dist/PortTool/  + dist/PortTool-v*-linux-x64-*.tar.gz
    macOS   : dist/PortTool.app + dist/PortTool-v*-macos-*.zip
"""

import os
import platform
import shutil
import subprocess
import sys
import tarfile
import zipfile
from datetime import datetime

# 本脚本位于 scripts/，项目根目录是它的上一级
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST_ROOT = os.path.join(ROOT, "dist")
VERSION = "1.0.3"

IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"

APP_NAME = "PortTool"

# CI 的 Windows runner 控制台是 cp1252，直接 print 中文会抛 UnicodeEncodeError。
# 强制 stdout/stderr 使用 UTF-8，并容忍无法编码的字符。
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


def run(cmd):
    print(">>", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        sys.exit("[ERROR] 命令执行失败，退出码 {}".format(result.returncode))


def platform_tag():
    if IS_WIN:
        return "win64"
    if IS_MAC:
        # CI 上 macos-latest 为 arm64，macos-13 为 x64
        return "macos-arm64" if platform.machine() == "arm64" else "macos-x64"
    return "linux-x64"


def readme_text():
    """生成中英双语的随包使用说明"""
    header = (
        "系统端口管理工具 / System Port Tool  v{ver}\n"
        "============================================================\n\n"
    ).format(ver=VERSION)

    if IS_WIN:
        zh = (
            "【中文】\n"
            "  运行：双击 PortTool.exe 即可，无需安装 Python 或任何依赖。\n"
            "        PortTool.exe 与 _internal 目录必须放在同一位置，请勿单独复制 exe。\n"
            "  提权：终止其他用户的进程需要管理员权限。\n"
            "        右键 PortTool.exe →「以管理员身份运行」。\n"
            "  安全提示：本程序未做代码签名，首次运行可能出现 SmartScreen 提示，\n"
            "        点击「更多信息」→「仍要运行」即可。\n"
            "  语言：首次启动按系统语言自动选择，界面右上角可随时切换，选择会被记住。\n"
            "  卸载：直接删除整个文件夹，不写入注册表、不留残留。\n"
        )
        en = (
            "[English]\n"
            "  Run: Double-click PortTool.exe. No Python or dependencies required.\n"
            "       PortTool.exe and the _internal folder must stay together;\n"
            "       do not copy the exe on its own.\n"
            "  Privileges: Killing processes owned by other users requires admin rights.\n"
            "       Right-click PortTool.exe -> \"Run as administrator\".\n"
            "  Security prompt: This build is not code-signed. SmartScreen may warn on\n"
            "       first launch. Click \"More info\" -> \"Run anyway\".\n"
            "  Language: Selected automatically from your OS language on first launch.\n"
            "       Switch anytime at the top right; your choice is remembered.\n"
            "  Uninstall: Delete the whole folder. Nothing is written to the registry.\n"
        )
        return header + en + "\n" + zh

    if IS_MAC:
        zh = (
            "【中文】\n"
            "  运行：双击 PortTool.app 即可，无需安装 Python。\n"
            "  首次打开被系统拦截：本程序未经 Apple 公证，首次打开会提示「无法验证开发者」。\n"
            "        解决方法：右键 PortTool.app →「打开」→ 再点「打开」。\n"
            "        或在终端执行：xattr -dr com.apple.quarantine PortTool.app\n"
            "  提权：终止属于其他用户的进程需要 sudo 运行。\n"
            "  语言：首次启动按系统语言自动选择，界面右上角可随时切换，选择会被记住。\n"
            "  卸载：将 PortTool.app 拖入废纸篓即可。\n"
        )
        en = (
            "[English]\n"
            "  Run: Double-click PortTool.app. No Python required.\n"
            "  First launch blocked: This app is not notarized by Apple, so Gatekeeper\n"
            "       will refuse to open it the first time. Right-click PortTool.app ->\n"
            "       \"Open\" -> \"Open\" again, or run:\n"
            "       xattr -dr com.apple.quarantine PortTool.app\n"
            "  Privileges: Killing processes owned by other users requires sudo.\n"
            "  Language: Selected automatically from your OS language on first launch.\n"
            "       Switch anytime at the top right; your choice is remembered.\n"
            "  Uninstall: Drag PortTool.app to the Trash.\n"
        )
        return header + en + "\n" + zh

    zh = (
        "【中文】\n"
        "  运行：./PortTool\n"
        "        可创建桌面快捷方式指向该文件。\n"
        "  提权：终止属于其他用户的进程需要 sudo 运行。\n"
        "  依赖：tkinter 依赖系统 libtk/libX11，若启动报错请安装：\n"
        "        Debian/Ubuntu: sudo apt install python3-tk\n"
        "        Fedora/RHEL  : sudo dnf install python3-tkinter\n"
        "  语言：首次启动按系统语言自动选择，界面右上角可随时切换，选择会被记住。\n"
        "  卸载：直接删除整个文件夹即可。\n"
    )
    en = (
        "[English]\n"
        "  Run: ./PortTool\n"
        "       You can create a desktop shortcut pointing to this file.\n"
        "  Privileges: Killing processes owned by other users requires sudo.\n"
        "  Dependencies: tkinter relies on the system libtk/libX11. If it fails to\n"
        "       start, install the tk bindings:\n"
        "       Debian/Ubuntu: sudo apt install python3-tk\n"
        "       Fedora/RHEL  : sudo dnf install python3-tkinter\n"
        "  Language: Selected automatically from your OS language on first launch.\n"
        "       Switch anytime at the top right; your choice is remembered.\n"
        "  Uninstall: Delete the whole folder.\n"
    )
    return header + en + "\n" + zh


def make_archive():
    """按平台选择压缩格式并打包"""
    tag = platform_tag()
    stamp = datetime.now().strftime("%Y%m%d")

    if IS_MAC:
        # .app 是目录，zip 更便于用户解压后保留包结构
        out = os.path.join(DIST_ROOT, "PortTool-v{}-{}-{}.zip".format(VERSION, tag, stamp))
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for folder, _, files in os.walk(os.path.join(DIST_ROOT, "PortTool.app")):
                for name in files:
                    full = os.path.join(folder, name)
                    rel = os.path.relpath(full, DIST_ROOT)
                    # 保留符号链接属性（.app 内部 framework 依赖 symlink）
                    zf.write(full, rel)
    elif IS_WIN:
        out = os.path.join(DIST_ROOT, "PortTool-v{}-{}-{}.zip".format(VERSION, tag, stamp))
        src = os.path.join(DIST_ROOT, "PortTool")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for folder, _, files in os.walk(src):
                for name in files:
                    full = os.path.join(folder, name)
                    arc = os.path.join("PortTool", os.path.relpath(full, src))
                    zf.write(full, arc)
    else:
        # Linux: tar.gz 才能保留可执行权限位
        out = os.path.join(DIST_ROOT, "PortTool-v{}-{}-{}.tar.gz".format(VERSION, tag, stamp))
        with tarfile.open(out, "w:gz") as tf:
            tf.add(os.path.join(DIST_ROOT, "PortTool"), arcname="PortTool")

    return out


def main():
    # 1. 清理旧产物
    for path in (os.path.join(ROOT, "build"), DIST_ROOT):
        if os.path.isdir(path):
            shutil.rmtree(path)

    # 2. PyInstaller 打包
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "porttool.spec"])

    # 3. 校验产物
    if IS_MAC:
        target = os.path.join(DIST_ROOT, "PortTool.app")
    else:
        target = os.path.join(DIST_ROOT, "PortTool")
    if not os.path.isdir(target):
        sys.exit("[ERROR] 未生成 {}".format(target))

    # 4. 写入分发说明
    doc_dir = target if not IS_MAC else os.path.join(target, "Contents", "Resources")
    # 内容英文在前，文件名同样用英文，避免非中文用户看到乱码文件名
    with open(os.path.join(doc_dir, "README.txt"), "w", encoding="utf-8") as f:
        f.write(readme_text())

    # 5. 打包压缩件
    out = make_archive()
    size_mb = os.path.getsize(out) / 1024 / 1024
    print("\n构建完成 / Build complete: {}".format(out))
    print("压缩包大小 / Archive size: {:.1f} MB".format(size_mb))
    print("分发目录 / Output dir: {}".format(target))


if __name__ == "__main__":
    main()