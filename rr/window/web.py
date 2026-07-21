import win32con
import win32gui

from rr import logger
from rr.window.exceptions import ChromeLegacyWindowNotFoundError, WindowNotFoundError
from rr.window.types import HWND


def enum_children(hwnd: int, children: list[HWND]):
    obj = HWND(
        value=hwnd,
        name=win32gui.GetWindowText(hwnd) or "",
        class_name=win32gui.GetClassName(hwnd) or "",
    )
    children.append(obj)


def get_children(hwnd: int):
    children: list[HWND] = []
    win32gui.EnumChildWindows(hwnd, enum_children, children)
    return children


def get_web_hwnd(title: str):
    hwnd = win32gui.FindWindow(None, title)
    if hwnd == 0:
        raise WindowNotFoundError("Browser window not found.")
    if win32gui.IsIconic(hwnd):
        logger.error("Window minimized, restoring...")
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    children = get_children(hwnd)
    for child in children:
        if child.name == "Chrome Legacy Window":
            return hwnd, child.value
        raise ChromeLegacyWindowNotFoundError(
            "Brave window not found with right title.Restarting Browser..."
        )


def get_is_my_games_hwnd(title: str = "MY.GAMES - Brave"):
    hwnd = win32gui.FindWindow(None, title)
    if hwnd == 0:
        return False
    return True
