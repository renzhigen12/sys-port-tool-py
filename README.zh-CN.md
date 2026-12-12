# 系统端口管理工具

[English](README.md) | **简体中文**

一个跨平台的端口管理桌面工具：查看系统正在使用的端口、查询哪个进程占用了某个端口，并可以直接终止它 —— 不用再记 `netstat`、`lsof` 或 `taskkill` 的参数。

支持 **Windows**、**Linux**、**macOS** 三大平台，提供免安装的独立可执行文件，用户无需安装 Python。

## 功能特性

- 🔍 **端口列表** —— 列出所有监听端口，以及对应的进程名、PID 和协议
- 🔎 **端口查询** —— 查询指定端口被哪些进程占用，显示详细信息
- ⚡ **进程管理** —— 终止占用端口的进程，操作前需确认
- 📡 **端口扫描** —— 扫描指定端口范围，找出空闲端口
- 🎨 **现代界面** —— 基于 Sun Valley 主题，耗时操作在后台线程执行，界面不会卡顿
- 🌐 **中英双语界面** —— 首次启动按操作系统语言自动选择（中文系统用中文，其余用英文），右上角下拉框可随时切换，选择会被记住
- 🪶 **轻量低占用** —— 无后台服务、不捆绑 Electron 运行时。实测 Windows 64 位版运行时占用约 **40 MB 内存**、解压后约 **27 MB 磁盘空间**；Linux/macOS 因内置 Tcl/Tk，解压后约 57–58 MB

## 下载安装

前往 [**Releases**](https://github.com/renzhigen12/sys-port-tool-py/releases/latest) 下载最新版本。

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 64 位 | `PortTool-*-win64-*.zip` | 解压后运行 `PortTool.exe` |
| Linux x64 | `PortTool-*-linux-x64-*.tar.gz` | 解压后运行 `./PortTool` |
| macOS（Apple Silicon） | `PortTool-*-macos-arm64-*.zip` | 解压后打开 `PortTool.app` |
| macOS（Intel） | `PortTool-*-macos-x64-*.zip` | 解压后打开 `PortTool.app` |

无需安装 Python，无需 `pip install`，解压即用。

### 首次运行提示

**Windows** —— 程序未做代码签名，首次运行时 SmartScreen 可能拦截。点击「更多信息」→「仍要运行」即可。

**macOS** —— 程序未经 Apple 公证，首次打开会被 Gatekeeper 阻止。可以**右键 `PortTool.app` →「打开」**并确认，或直接清除隔离属性：

```bash
xattr -dr com.apple.quarantine PortTool.app
```

**Linux** —— `tkinter` 依赖系统的 Tcl/Tk 和 X11 库，大多数桌面发行版已自带。若启动报错，请安装 tk 绑定：

```bash
sudo apt install python3-tk      # Debian / Ubuntu
sudo dnf install python3-tkinter # Fedora / RHEL
```

### 管理员 / root 权限

终止属于其他用户的进程需要提升权限：

- **Windows** —— 右键 `PortTool.exe` →「以管理员身份运行」
- **Linux / macOS** —— 在终端中用 `sudo` 启动

不提权也能正常浏览端口，只是无法终止不属于当前用户的进程。

## 从源码运行

需要 **Python 3.9+**。

```bash
git clone https://github.com/renzhigen12/sys-port-tool-py.git
cd sys-port-tool-py
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## 打包为独立可执行文件

PyInstaller **不支持交叉编译** —— 每个平台必须在对应系统上构建。仓库内置的 CI 工作流会自动完成这一步。

### 本地构建

```bash
pip install pyinstaller pillow
python scripts/make_icon.py      # 重新生成 .ico / .png / .icns
python scripts/build.py          # 产物输出到 dist/
```

各平台产物：

| 平台 | 产物 |
|---|---|
| Windows | `dist/PortTool/` + `PortTool-v*-win64-*.zip` |
| Linux | `dist/PortTool/` + `PortTool-v*-linux-x64-*.tar.gz` |
| macOS | `dist/PortTool.app` + `PortTool-v*-macos-*.zip` |

Windows 版本采用 **onedir**（目录分发）而非单文件 —— 一个会枚举进程并终止进程的单文件 exe 高度符合杀毒软件的启发式特征，很容易被 Windows Defender 误报。

### 自动构建

[`.github/workflows/build.yml`](.github/workflows/build.yml) 会在每次推送到 `main` 时并行构建所有平台，推送 `v*` tag 时自动发布 GitHub Release。

```bash
git tag v1.0.0
git push origin v1.0.0
```

另有独立的 `compat` job，在每次推送时用 **Python 3.9、3.10、3.12** 验证源码兼容性 —— 它会导入全部模块，并在 `xvfb` 虚拟屏幕下真实创建一个 Tk 窗口，在不产出安装包的前提下拦截语法和 API 兼容性回退。正式发布的包始终用 3.12 构建。

每个平台的构建之后都会跑一次**冒烟测试**（`tests/smoke_test.py`）：真正启动打包出的二进制，保持运行数秒，并确认出现了正常的应用窗口。那些「能构建但一启动就崩」的产物——最常见的打包故障——会让 job 直接失败，而不是被发布出去。

本地也可以跑同样的检查：

```bash
python tests/check_compat.py
python tests/smoke_test.py   # 需先构建 dist/ 产物
```

## 项目结构

```
port-tool/
├── main.py                    # 程序入口
├── port_gui.py                # tkinter 界面
├── port_manager.py            # 端口 / 进程核心逻辑（psutil）
├── i18n.py                    # 界面多语言词条（中文 / English）
├── assets/                    # 图标与预览图
│   ├── icon.ico               # Windows 图标
│   ├── icon.icns              # macOS 图标
│   ├── icon.png               # Linux 窗口图标
│   └── icon_preview.png       # 生成的预览图，不参与打包
├── scripts/
│   ├── make_icon.py           # 生成图标到 assets/
│   └── build.py               # 打包脚本
├── tests/
│   ├── check_compat.py        # Python 版本 / 导入 / GUI 检查
│   └── smoke_test.py          # 启动打包产物做冒烟测试
├── porttool.spec              # PyInstaller 配置（三平台通用）
├── requirements.txt
├── runPortTool.bat            # Windows 源码启动器
└── .github/workflows/build.yml
```

## 技术实现

- **GUI 框架** —— tkinter + `sv-ttk`（Sun Valley 主题）
- **系统信息** —— `psutil`，枚举网络连接和进程
- **多线程** —— 耗时操作放在后台线程，避免界面卡顿
- **端口扫描** —— `socket` 配合线程池并发探测

## 构建须知与限制

- 在较新发行版上构建的 Linux 二进制**无法运行**于更老的系统（glibc 只向下兼容）。CI 特意固定在 Ubuntu 22.04 上构建。
- macOS 版本的签名和公证均未完成，用户需要手动绕过一次 Gatekeeper，方法见上文。
- Windows 版本未签名，可能触发 SmartScreen 或杀毒软件告警。

## 许可证

[MIT](LICENSE)