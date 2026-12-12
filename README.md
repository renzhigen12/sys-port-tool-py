# Port Tool

**English** | [简体中文](README.zh-CN.md)

A cross-platform desktop GUI for inspecting and managing system network ports. See which ports are in use, find out which process is holding a port, and terminate it — without reaching for `netstat`, `lsof`, or `taskkill`.

Runs on **Windows**, **Linux**, and **macOS**. Ships as a standalone executable — no Python installation required.

## Features

- 🔍 **Port list** — all listening ports with their owning process, PID, and protocol
- 🔎 **Port lookup** — query a specific port to see exactly what is bound to it
- ⚡ **Process management** — kill the process occupying a port, with confirmation
- 📡 **Port scanner** — scan a port range to find which ports are free
- 🎨 **Modern UI** — themed interface (Sun Valley ttk) with async operations that never block the window
- 🌐 **Bilingual UI** — English and 中文. The interface picks its language from your OS on first launch (Chinese systems get 中文, everything else gets English), and you can switch anytime from the dropdown in the top-right corner. Your choice is remembered.
- 🪶 **Lightweight** — no background service and no Electron runtime. Measured on Windows 64-bit: about **40 MB of RAM** while running and **27 MB on disk** after extraction. The Linux/macOS packages are larger (57–58 MB extracted) because they bundle Tcl/Tk.

## Download

Grab the latest build from [**Releases**](https://github.com/renzhigen12/sys-port-tool-py/releases/latest).

| Platform | File | Notes |
|---|---|---|
| Windows 64-bit | `PortTool-*-win64-*.zip` | Extract, then run `PortTool.exe` |
| Linux x64 | `PortTool-*-linux-x64-*.tar.gz` | Extract, then run `./PortTool` |
| macOS (Apple Silicon) | `PortTool-*-macos-arm64-*.zip` | Extract, then open `PortTool.app` |
| macOS (Intel) | `PortTool-*-macos-x64-*.zip` | Extract, then open `PortTool.app` |

No Python, no `pip install`, no dependencies. Unzip and run.

### First-launch notes

**Windows** — The executable is not code-signed, so SmartScreen may warn on first run. Click **More info** → **Run anyway**.

**macOS** — The app is not notarized by Apple, so Gatekeeper will block it on first launch. Either **right-click `PortTool.app` → Open** and confirm, or clear the quarantine flag:

```bash
xattr -dr com.apple.quarantine PortTool.app
```

**Linux** — `tkinter` relies on the system Tcl/Tk and X11 libraries. Most desktop distributions include them. If the app fails to start, install the tk bindings:

```bash
sudo apt install python3-tk      # Debian / Ubuntu
sudo dnf install python3-tkinter # Fedora / RHEL
```

### Administrator / root privileges

Killing processes owned by other users requires elevated privileges:

- **Windows** — right-click `PortTool.exe` → **Run as administrator**
- **Linux / macOS** — launch from a terminal with `sudo`

The app runs fine without elevation; you just can't terminate processes you don't own.

## Run from source

Requires **Python 3.9+**.

```bash
git clone https://github.com/renzhigen12/sys-port-tool-py.git
cd sys-port-tool-py
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Build a standalone executable

PyInstaller **cannot cross-compile** — each platform must be built on its own OS. The included CI workflow does this automatically.

### Local build

```bash
pip install pyinstaller pillow
python scripts/make_icon.py      # regenerate .ico / .png / .icns
python scripts/build.py          # outputs to dist/
```

Output per platform:

| Platform | Output |
|---|---|
| Windows | `dist/PortTool/` + `PortTool-v*-win64-*.zip` |
| Linux | `dist/PortTool/` + `PortTool-v*-linux-x64-*.tar.gz` |
| macOS | `dist/PortTool.app` + `PortTool-v*-macos-*.zip` |

The Windows build uses **onedir** rather than onefile — a single-file executable that enumerates processes and terminates them is a strong match for malware heuristics and tends to get flagged by Windows Defender.

### Automated builds

[`.github/workflows/build.yml`](.github/workflows/build.yml) builds all platforms in parallel on every push to `main`, and publishes a GitHub Release when a `v*` tag is pushed.

```bash
git tag v1.0.0
git push origin v1.0.0
```

A separate `compat` job verifies the source against **Python 3.9, 3.10 and 3.12** on every push — it imports every module and creates a real Tk window under `xvfb`, catching syntax and API regressions without producing an artifact. Releases are always built with 3.12.

Each platform build is followed by a **smoke test** (`tests/smoke_test.py`) that actually launches the packaged binary, holds it open for a few seconds, and confirms a real application window appeared. A binary that builds but crashes on launch — the most common packaging failure — fails the job instead of shipping.

To run the same check locally:

```bash
python tests/check_compat.py
python tests/smoke_test.py   # requires a build in dist/
```

## Project structure

```
port-tool/
├── main.py                    # Entry point
├── port_gui.py                # tkinter interface
├── port_manager.py            # Port/process logic (psutil)
├── i18n.py                    # UI translations (English / 中文)
├── assets/                    # Icons and preview image
│   ├── icon.ico               # Windows icon
│   ├── icon.icns              # macOS icon
│   ├── icon.png               # Linux window icon
│   └── icon_preview.png       # Generated preview, not packaged
├── scripts/
│   ├── make_icon.py           # Generates icons into assets/
│   └── build.py               # Packaging script
├── tests/
│   ├── check_compat.py        # Python version / import / GUI check
│   └── smoke_test.py          # Launches the packaged binary
├── porttool.spec              # PyInstaller config (all platforms)
├── requirements.txt
├── runPortTool.bat            # Windows source launcher
└── .github/workflows/build.yml
```

## How it works

- **GUI** — tkinter with the `sv-ttk` Sun Valley theme
- **System info** — `psutil` for connection and process enumeration
- **Concurrency** — background threads keep the UI responsive during scans
- **Port scanning** — `socket` with a thread pool

## Build notes and limitations

- Linux binaries built on newer distributions will **not** run on older ones (glibc is forward-compatible only). CI builds against Ubuntu 22.04 deliberately.
- macOS builds are unsigned and unnotarized. Users must bypass Gatekeeper once; see above.
- Windows releases are unsigned and may trigger SmartScreen or antivirus warnings.

## License

[MIT](LICENSE)