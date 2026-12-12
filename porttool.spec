# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置 - 系统端口管理工具（Windows / Linux / macOS）

构建: python -m PyInstaller --noconfirm --clean porttool.spec

平台差异:
- Windows : dist/PortTool/PortTool.exe     （目录分发，降低 Defender 误报）
- Linux   : dist/PortTool/PortTool         （目录分发，需在较老发行版构建以兼容 glibc）
- macOS   : dist/PortTool.app              （.app 包，双击运行）

注意: PyInstaller 不支持交叉编译，每个平台必须在对应系统上构建。
"""

import os
import sys

IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"

block_cipher = None

# 随程序分发的资源，按平台挑选图标格式。
# 源目录是 assets/，打包后仍放在 assets/，这样源码运行和打包运行
# 都使用同一套相对路径（assets/icon.*），无需分支判断。
if IS_WIN:
    datas = [("assets/icon.ico", "assets")]
elif IS_MAC:
    datas = [("assets/icon.icns", "assets")]
else:
    datas = [("assets/icon.png", "assets")]

# Linux/mac 上窗口图标读的是 png
if not IS_WIN:
    datas.append(("assets/icon.png", "assets"))

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "sv_ttk",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # 排除用不到的大体积模块，减小分发体积
    excludes=[
        "numpy",
        "pandas",
        "matplotlib",
        "scipy",
        "PIL",
        "pytest",
        "setuptools",
        "pip",
    ],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

# EXE 参数按平台区分：uac_admin / icon 只在 Windows 生效
exe_kwargs = dict(
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # GUI 程序，不弹控制台
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

if IS_WIN:
    exe_kwargs.update(
        icon="assets/icon.ico",
        # 需要「杀死进程」权限。设 True 会每次启动弹 UAC，
        # 保持 False 由用户自行「以管理员身份运行」更友好。
        uac_admin=False,
    )

if IS_MAC:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name="PortTool",
        bundle_identifier="com.renzhigen.porttool",
        **exe_kwargs,
    )
    # macOS 必须打成 .app，否则双击无法启动
    app = BUNDLE(
        exe,
        a.binaries,
        a.datas,
        name="PortTool.app",
        icon="assets/icon.icns",
        bundle_identifier="com.renzhigen.porttool",
        info_plist={
            "CFBundleName": "PortTool",
            "CFBundleDisplayName": "系统端口管理工具",
            "CFBundleShortVersionString": "1.0.3",
            "CFBundleVersion": "1.0.3",
            "NSHighResolutionCapable": True,
            # 未做签名/公证时，避免被 Gatekeeper 直接判定为损坏
            "LSMinimumSystemVersion": "10.15",
        },
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name="PortTool",
        **exe_kwargs,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        upx_exclude=[],
        name="PortTool",
    )