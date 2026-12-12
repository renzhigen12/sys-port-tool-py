#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
界面多语言支持（中文 / English）

用法:
    from i18n import t, set_language, get_language
    label = t("refresh_ports")
    label = t("found_ports", n=12)

语言选择会被记忆到用户目录下的配置文件，下次启动自动沿用。
"""

import json
import os
import sys

DEFAULT_LANGUAGE = "zh"
SUPPORTED = ("zh", "en")

# 语言名称用于菜单展示，始终以各自语言呈现
LANGUAGE_NAMES = {"zh": "中文", "en": "English"}


def _config_dir():
    """按平台约定返回用户配置目录"""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(base, "PortTool")
    if sys.platform == "darwin":
        return os.path.join(os.path.expanduser("~"), "Library", "Application Support", "PortTool")
    # Linux 遵循 XDG 规范
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "PortTool")


CONFIG_PATH = os.path.join(_config_dir(), "settings.json")

# ---------------------------------------------------------------------------
# 词条表
# 带占位符的用 {name} 形式，通过 t("key", name=value) 填充。
# ---------------------------------------------------------------------------
TRANSLATIONS = {
    "zh": {
        # 窗口与标题
        "app_title": "系统端口管理工具",
        "language": "语言",

        # 主操作区
        "refresh_ports": "刷新端口列表",
        "query_port_label": "查询端口:",
        "query": "查询",
        "kill_selected": "杀死选中进程",
        "ready": "就绪",

        # 标签页
        "tab_port_list": "端口列表",
        "tab_port_scan": "端口扫描",
        "tab_process_detail": "进程详情",

        # 表格列
        "col_port": "端口",
        "col_process": "进程名",
        "col_pid": "PID",
        "col_status": "状态",
        "col_local": "本地地址",
        "col_remote": "远程地址",

        # 端口扫描
        "scan_settings": "扫描设置",
        "port_range": "端口范围:",
        "range_from": "从",
        "range_to": "到",
        "start_scan": "开始扫描",
        "scan_results": "扫描结果",

        # 进程详情
        "process_info": "进程信息",
        "kill_port_process": "杀死该端口的进程",
        "current_port": "当前端口: {}",

        # 状态栏
        "refreshing": "正在刷新端口列表...",
        "found_ports": "发现 {n} 个正在使用的端口",
        "refresh_failed": "刷新失败: {error}",
        "querying_port": "正在查询端口 {port}...",
        "port_occupied": "端口 {port} 被进程占用",
        "port_free": "端口 {port} 未被占用",
        "query_failed": "查询失败: {error}",
        "killing_process": "正在杀死进程 {pid}...",
        "kill_success": "成功杀死进程 {pid}",
        "kill_failed": "杀死进程 {pid} 失败",
        "kill_error": "杀死进程失败: {error}",
        "scanning": "正在扫描端口 {start}-{end}...",
        "scan_done": "端口扫描完成 - 用时 {duration:.2f}s",
        "scan_failed": "扫描失败: {error}",

        # 弹窗标题
        "warning": "警告",
        "error": "错误",
        "success": "成功",
        "failed": "失败",
        "query_result": "查询结果",

        # 弹窗内容
        "enter_port": "请输入要查询的端口号",
        "invalid_port": "无效的端口号: {error}",
        "select_port_first": "请先选择要杀死进程的端口",
        "cannot_get_pid": "无法获取进程ID",
        "confirm_kill": "确定要杀死进程 {name} (PID: {pid}) 吗？\n\n此操作可能导致相关程序异常退出。",
        "killed_ok": "已成功杀死进程 {pid}",
        "kill_permission_denied": "无法杀死进程 {pid}，可能权限不足",
        "kill_error_detail": "杀死进程时出错: {error}",
        "no_port_selected": "请先在上方输入要扫描的端口范围",
        "invalid_range": "无效的端口范围: {error}",
        "confirm_scan": "即将扫描端口范围 {start}-{end}，共 {count} 个端口。\n\n范围较大时可能耗时较长，是否继续？",
        "no_process_to_kill": "没有可操作的进程",
        "confirm_exit": "确定要退出端口管理工具吗？",
        "exit": "退出",
        "kill_confirm_title": "确认操作",

        # 扫描输出区
        "scan_starting": "正在快速扫描端口 {start}-{end}...",
        "scan_multithread": "使用多线程并发扫描，请稍候...",
        "scan_summary_done": "\n扫描完成！用时 {duration:.2f} 秒",
        "scan_total": "总扫描端口数: {n}",
        "scan_available_count": "可用端口数: {n}",
        "scan_busy_count": "占用端口数: {n}",
        "scan_top_available": "\n前20个可用端口: {ports}",
        "scan_top_busy": "\n前20个占用端口: {ports}",
        "scan_more": " ... (共{n}个)",
        "scan_error": "\n扫描出错: {error}",

        # 进程详情区
        "no_process_found": "端口未被占用或查询失败",
        "port_not_occupied": "端口 {port}: 未指定",
        "port_unspecified": "未指定端口",
        "no_port_input": "未指定端口号",
        "invalid_port_short": "无效的端口号",
        "detail_killing": "正在杀死进程 {pid}...",
        "detail_kill_success": "成功杀死进程 {pid}",
        "detail_killed_ok": "已成功杀死进程 {pid}",
        "detail_kill_failed": "杀死进程 {pid} 失败",
        "detail_kill_denied": "无法杀死进程 {pid}，可能权限不足",
        "detail_kill_error": "杀死进程时出错: {error}",

        # 进程信息的字段名
        "info_port": "端口",
        "info_pid": "进程 ID",
        "info_name": "进程名",
        "info_status": "状态",
        "info_exe": "可执行文件",
        "info_cmdline": "命令行",
        "info_user": "用户",
        "info_memory": "内存占用",
        "info_threads": "线程数",
        "info_create_time": "启动时间",
        "info_local": "本地地址",
        "info_remote": "远程地址",
        "info_unknown": "未知",
    },
    "en": {
        # Window and title
        "app_title": "System Port Tool",
        "language": "Language",

        # Main actions
        "refresh_ports": "Refresh",
        "query_port_label": "Port:",
        "query": "Query",
        "kill_selected": "Kill Selected",
        "ready": "Ready",

        # Tabs
        "tab_port_list": "Ports",
        "tab_port_scan": "Scanner",
        "tab_process_detail": "Process Details",

        # Table columns
        "col_port": "Port",
        "col_process": "Process",
        "col_pid": "PID",
        "col_status": "State",
        "col_local": "Local Address",
        "col_remote": "Remote Address",

        # Port scanner
        "scan_settings": "Scan Settings",
        "port_range": "Port Range:",
        "range_from": "From",
        "range_to": "To",
        "start_scan": "Start Scan",
        "scan_results": "Results",

        # Process details
        "process_info": "Process Information",
        "kill_port_process": "Kill Process on This Port",
        "current_port": "Current port: {}",

        # Status bar
        "refreshing": "Refreshing port list...",
        "found_ports": "{n} port(s) in use",
        "refresh_failed": "Refresh failed: {error}",
        "querying_port": "Querying port {port}...",
        "port_occupied": "Port {port} is in use",
        "port_free": "Port {port} is free",
        "query_failed": "Query failed: {error}",
        "killing_process": "Killing process {pid}...",
        "kill_success": "Process {pid} killed",
        "kill_failed": "Failed to kill process {pid}",
        "kill_error": "Kill failed: {error}",
        "scanning": "Scanning ports {start}-{end}...",
        "scan_done": "Scan complete - {duration:.2f}s",
        "scan_failed": "Scan failed: {error}",

        # Dialog titles
        "warning": "Warning",
        "error": "Error",
        "success": "Success",
        "failed": "Failed",
        "query_result": "Query Result",

        # Dialog bodies
        "enter_port": "Please enter a port number to query.",
        "invalid_port": "Invalid port number: {error}",
        "select_port_first": "Select a port from the list first.",
        "cannot_get_pid": "Unable to determine the process ID.",
        "confirm_kill": "Kill process {name} (PID: {pid})?\n\nThe associated application may terminate unexpectedly.",
        "killed_ok": "Process {pid} was killed.",
        "kill_permission_denied": "Cannot kill process {pid}. Permission denied.",
        "kill_error_detail": "Error while killing process: {error}",
        "no_port_selected": "Enter a port range above to scan.",
        "invalid_range": "Invalid port range: {error}",
        "confirm_scan": "About to scan ports {start}-{end} ({count} ports).\n\nLarge ranges can take a while. Continue?",
        "no_process_to_kill": "No process to operate on.",
        "confirm_exit": "Are you sure you want to quit Port Tool?",
        "exit": "Exit",
        "kill_confirm_title": "Confirm",

        # Scan output area
        "scan_starting": "Scanning ports {start}-{end}...",
        "scan_multithread": "Scanning with concurrent threads, please wait...",
        "scan_summary_done": "\nScan complete in {duration:.2f}s",
        "scan_total": "Ports scanned: {n}",
        "scan_available_count": "Available: {n}",
        "scan_busy_count": "In use: {n}",
        "scan_top_available": "\nFirst 20 available ports: {ports}",
        "scan_top_busy": "\nFirst 20 ports in use: {ports}",
        "scan_more": " ... ({n} total)",
        "scan_error": "\nScan error: {error}",

        # Process detail area
        "no_process_found": "Port is not in use, or the lookup failed.",
        "port_not_occupied": "Port {port}: not specified",
        "port_unspecified": "No port specified",
        "no_port_input": "No port number specified.",
        "invalid_port_short": "Invalid port number.",
        "detail_killing": "Killing process {pid}...",
        "detail_kill_success": "Process {pid} killed",
        "detail_killed_ok": "Process {pid} was killed.",
        "detail_kill_failed": "Failed to kill process {pid}",
        "detail_kill_denied": "Cannot kill process {pid}. Permission denied.",
        "detail_kill_error": "Error while killing process: {error}",

        # Process info field labels
        "info_port": "Port",
        "info_pid": "Process ID",
        "info_name": "Name",
        "info_status": "State",
        "info_exe": "Executable",
        "info_cmdline": "Command line",
        "info_user": "User",
        "info_memory": "Memory",
        "info_threads": "Threads",
        "info_create_time": "Started",
        "info_local": "Local address",
        "info_remote": "Remote address",
        "info_unknown": "Unknown",
    },
}

_current = DEFAULT_LANGUAGE


def _classify_locale(value):
    """把 locale / 语言标识归类为 'zh' 或 'en'。

    返回 None 表示该值没有明确语言信息（如 C、POSIX、空值），
    需要继续尝试下一个来源。
    """
    if not value:
        return None
    # 统一分隔符并转小写，兼容 zh_CN / zh-CN / zh.CN / zh_CN.UTF-8 等写法
    normalized = value.strip().replace("-", "_").replace(".", "_").lower()
    if not normalized:
        return None
    # C / POSIX 只表示"未设置"，不代表英文，继续找其他来源
    if normalized in ("c", "posix"):
        return None
    if normalized.startswith("zh"):
        return "zh"
    # 其余任何明确的语言标识都按英文处理，不输出第三种语言
    return "en"


def detect_system_language():
    """根据操作系统语言决定默认语言。

    中文系统（zh、zh-CN、zh_CN.UTF-8、zh-Hans、zh-Hant 等）用中文，
    其余一律用英文。

    优先级：用户显式设置的 locale 环境变量 > 系统 UI 语言 > Python locale。
    """
    # 1. 环境变量：用户在终端里显式指定过语言时应当尊重
    for var in ("LC_ALL", "LC_MESSAGES", "LANGUAGE", "LANG"):
        result = _classify_locale(os.environ.get(var))
        if result:
            return result

    # 2. Windows 上 locale 相关环境变量常常缺失，用 Win32 API 取系统 UI 语言
    if sys.platform == "win32":
        try:
            import ctypes
            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            # 主语言 ID 位于低 10 位，0x04 即中文（含简繁）
            return "zh" if (lang_id & 0x3FF) == 0x04 else "en"
        except Exception:
            pass

    # 3. 其他平台兜底：Python 的 locale 模块
    try:
        import locale
        loc = locale.getlocale()[0] or locale.getdefaultlocale()[0]
        result = _classify_locale(loc)
        if result:
            return result
    except Exception:
        pass

    # 完全识别不出时按英文处理
    return "en"


def _load_saved_language():
    """优先使用用户上次的选择，没有记录则跟随系统语言"""
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            lang = json.load(f).get("language")
        if lang in SUPPORTED:
            return lang
    except (OSError, ValueError):
        pass
    return detect_system_language()


def _save_language(lang):
    """尽力保存语言选择，失败（如只读目录）不影响程序运行"""
    try:
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        data = {}
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, encoding="utf-8") as f:
                    data = json.load(f)
            except (OSError, ValueError):
                data = {}
        data["language"] = lang
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def get_language():
    return _current


def set_language(lang, persist=True):
    """切换语言，返回是否发生了实际变化"""
    global _current
    if lang not in SUPPORTED:
        return False
    changed = lang != _current
    _current = lang
    if persist:
        _save_language(lang)
    return changed


def t(key, **kwargs):
    """取当前语言的词条，支持 {name} 占位符"""
    table = TRANSLATIONS.get(_current) or TRANSLATIONS[DEFAULT_LANGUAGE]
    text = table.get(key)
    if text is None:
        # 回退到默认语言，再回退到 key 本身，避免界面上出现空白
        text = TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return text
    return text


# 启动时读取上次保存的语言
_current = _load_saved_language()