#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包产物冒烟测试 / Smoke test for packaged builds

验证 dist/ 下的可执行文件能真正启动，而不是只确认"构建成功"。

检查项:
1. 可执行文件存在且具备可执行权限
2. 启动后进程能存活若干秒（启动即崩溃是最常见的打包问题）
3. 进程没有异常退出码
4. 能正常终止

因为被测程序是 GUI，在没有显示环境的机器上需要虚拟屏幕：
    Linux : xvfb-run --auto-servernum python tests/smoke_test.py
    macOS : 原生有窗口服务，直接运行即可
    Windows: 直接运行即可

用法:
    python tests/smoke_test.py [--timeout 8]

退出码 0 表示通过。
"""

import argparse
import os
import shutil
import signal
import subprocess
import sys
import time

# 本脚本位于 tests/，项目根目录是它的上一级
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST_ROOT = os.path.join(ROOT, "dist")

IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


def find_executable():
    """定位打包产物的主程序"""
    if IS_MAC:
        candidate = os.path.join(DIST_ROOT, "PortTool.app", "Contents", "MacOS", "PortTool")
        if os.path.isfile(candidate):
            return candidate
        return None

    name = "PortTool.exe" if IS_WIN else "PortTool"
    candidate = os.path.join(DIST_ROOT, "PortTool", name)
    if os.path.isfile(candidate):
        return candidate
    return None


def fail(message):
    print("[FAIL] {}".format(message))
    return 1


def _verify_window(pid):
    """确认进程真的建立了图形界面，而不是卡在错误弹窗里。

    返回 True/False；无法判断时返回 True（不因检测手段缺失而误报失败）。
    """
    try:
        import psutil
    except ImportError:
        print("[SKIP] 未安装 psutil，跳过窗口检查")
        return True

    time.sleep(1.0)
    try:
        p = psutil.Process(pid)
    except psutil.NoSuchProcess:
        return False

    # 收集进程及其子进程，打包后的程序可能把 GUI 放在子进程里
    procs = [p]
    try:
        procs.extend(p.children(recursive=True))
    except Exception:
        pass

    for proc in procs:
        try:
            connections = proc.net_connections(kind="inet")
        except Exception:
            connections = []
        try:
            threads = proc.num_threads()
        except Exception:
            threads = 0

        # GUI 程序启动后通常会建立监听或至少多个线程；
        # 卡在 MessageBox 的进程往往线程数很少且无网络活动。
        if IS_WIN:
            try:
                import ctypes
                from ctypes import wintypes

                user32 = ctypes.windll.user32
                found = []

                @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
                def _cb(hwnd, lparam):
                    owner = wintypes.DWORD()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
                    if owner.value == proc.pid and user32.IsWindowVisible(hwnd):
                        length = user32.GetWindowTextLengthW(hwnd)
                        if length > 0:
                            buf = ctypes.create_unicode_buffer(length + 1)
                            user32.GetWindowTextW(hwnd, buf, length + 1)
                            title = buf.value
                            found.append(title)
                    return True

                user32.EnumWindows(_cb, 0)
                if found:
                    # PyInstaller / Tk 启动失败时会弹出标题为 Error 的对话框，
                    # 这种「窗口存在」反而是失败信号。
                    error_titles = {"error", "fatal error", "错误", "致命错误"}
                    bogus = [t for t in found if t.strip().lower() in error_titles]
                    if bogus:
                        print("[FAIL] 检测到错误对话框: {}".format(", ".join(bogus)))
                        return False
                    print("[OK]   检测到窗口: {}".format(", ".join(found[:3])))
                    return True
            except Exception:
                pass
        else:
            # Linux / macOS 没有统一的窗口 API，用线程数做粗略判断
            if threads > 1:
                print("[OK]   进程正常运行（{} 个线程）".format(threads))
                return True

    return False


def _read_log(log_file):
    """从临时文件读出子进程输出（不会阻塞）"""
    if log_file is None:
        return ""
    try:
        log_file.flush()
        log_file.seek(0)
        data = log_file.read(65536)
        return data.decode("utf-8", errors="replace").strip()
    except Exception:
        return ""


def _dump_and_fail(proc, message, log_file=None):
    """输出进程残留信息后判定失败"""
    text = _read_log(log_file)
    print("[FAIL] {}".format(message))
    if text:
        print("--- 进程输出 ---")
        print(text[-3000:])
        print("----------------")
    try:
        proc.kill()
        proc.wait(timeout=5)
    except Exception:
        pass
    return 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=8.0,
                        help="进程需要存活的秒数，默认 8 秒")
    args = parser.parse_args()

    print("=" * 60)
    print("冒烟测试 / Smoke test  ({})".format(sys.platform))
    print("=" * 60)

    exe = find_executable()
    if not exe:
        return fail("未找到打包产物，请先运行 python scripts/build.py")

    size_mb = os.path.getsize(exe) / 1024 / 1024
    print("[OK]   找到可执行文件: {:.1f} MB".format(size_mb))
    print("       {}".format(exe))

    if not IS_WIN and not os.access(exe, os.X_OK):
        return fail("可执行文件缺少执行权限")

    # macOS 上直接运行 .app 内的二进制，等价于双击启动
    env = dict(os.environ)
    # 无显示环境下 Tk 需要虚拟屏幕，由调用方用 xvfb-run 提供
    if not IS_WIN and not IS_MAC and not env.get("DISPLAY"):
        print("[WARN] 未检测到 DISPLAY，Linux 上请用 xvfb-run 运行本脚本")

    print("[..]   启动进程，观察 {:.0f} 秒".format(args.timeout))
    # 输出重定向到临时文件而非 PIPE：GUI 进程卡在弹窗时 PIPE 会阻塞读取
    import tempfile
    log_file = tempfile.TemporaryFile(mode="w+b")
    try:
        proc = subprocess.Popen(
            [exe],
            cwd=os.path.dirname(exe),
            stdout=log_file,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            env=env,
        )
    except OSError as e:
        log_file.close()
        return fail("无法启动进程: {}".format(e))

    # 观察指定时长，期间进程不应退出
    deadline = time.time() + args.timeout
    died_early = None
    while time.time() < deadline:
        code = proc.poll()
        if code is not None:
            died_early = code
            break
        time.sleep(0.25)

    if died_early is not None:
        print("[FAIL] 进程在 {:.0f} 秒内退出，退出码 {}".format(args.timeout, died_early))
        text = _read_log(log_file)
        if text:
            print("--- 进程输出 ---")
            print(text[-3000:])
            print("----------------")
        log_file.close()
        return 1

    print("[OK]   进程存活超过 {:.0f} 秒，未崩溃".format(args.timeout))

    # 程序缺失资源（如 _internal）时可能卡在错误对话框而不是退出，
    # 仅看存活会误判为成功。这里确认它确实创建了正常的 GUI 窗口。
    if not _verify_window(proc.pid):
        result = _dump_and_fail(proc, "进程未创建正常窗口，可能卡在错误对话框", log_file)
        log_file.close()
        return result

    # 正常终止
    try:
        if IS_WIN:
            subprocess.run(
                ["taskkill", "/F", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            proc.send_signal(signal.SIGTERM)
        proc.wait(timeout=10)
        print("[OK]   进程已终止")
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)
        print("[OK]   进程强制终止")
    except Exception as e:
        print("[WARN] 终止进程时出现问题: {}".format(e))
    finally:
        log_file.close()

    print("-" * 60)
    print("结果: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())