import os
import re
import socket
import subprocess
import time
from pathlib import Path

import psutil
import win32gui
import win32process

from rr.constants import BRAVE_PORTABLE_PATH
from rr.exceptions import ExistingProcessFound
from rr.window.exceptions import WindowNotFoundError


def get_root_pid(process: psutil.Process) -> int:
    parent = process.parent()
    if not parent:
        return process.pid
    if "python" in parent.name():
        return get_root_pid(parent)
    return process.pid


def check_existing_bot_processes(server: str, worker: str):
    # sometimes one python process can spawn another python process
    # and there are multiple python processes of single instance
    # so, we need to find the root pid and compare
    self = get_root_pid(psutil.Process(os.getpid()))
    proc_iter = psutil.process_iter()
    for i in proc_iter:
        try:
            cmd_line = " ".join(i.cmdline()[1:])
            match = re.match(r"(-m rr|main\.py) (\S+) (\S+)", cmd_line)
            if match is None:
                continue
            mserver, mworker = match.group(2), match.group(3)
            if (
                "python" in i.name()
                and mserver == server
                and mworker == worker
                and get_root_pid(i) != self
            ):
                raise ExistingProcessFound(
                    f"Another instance of bot is already running for worker {worker}."
                )
        except psutil.Error:
            pass


def start_brave_portable_instance(user_data_dir: Path, port: int) -> psutil.Process:
    process = subprocess.Popen(
        [
            BRAVE_PORTABLE_PATH,
            f"--remote-debugging-port={port}",
            "--remote-allow-origins=*",
            "--no-first-run",
            "--no-default-browser-check",
            "--window-size=500,890",
            "--disable-popup-blocking",
            "--disable-session-crashed-bubble",
            "--disable-component-update",
            "--disable-background-networking",
            f"--user-data-dir={user_data_dir}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(5)
    process = psutil.Process(process.pid)
    return process


def get_free_port():
    """Find an unused TCP port."""
    s = socket.socket()
    s.bind(("", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def get_window_pid(window_name: str) -> int:
    # config.title is the window_name to look for
    hwnd = win32gui.FindWindow(None, window_name)
    if hwnd:
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        return pid
    else:
        raise WindowNotFoundError


def get_browser_process(user_data_dir: Path) -> tuple[int, psutil.Process | None]:
    for proc in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if proc.info["name"] and "brave" in proc.info["name"].lower():
                cmdline = proc.info["cmdline"]

                user_data_dir_arg = None
                port_arg = None

                for arg in cmdline:
                    if arg.startswith("--user-data-dir="):
                        user_data_dir_arg = Path(arg.split("=", 1)[1]).resolve()
                    if arg.startswith("--remote-debugging-port="):
                        port_arg = int(arg.split("=", 1)[1])

                if user_data_dir_arg == user_data_dir and port_arg is not None:
                    return port_arg, proc

        except (psutil.NoSuchProcess, psutil.AccessDenied, ValueError):
            continue
    return -1, None
