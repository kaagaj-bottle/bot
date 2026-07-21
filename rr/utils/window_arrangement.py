import winreg

import win32api
import win32con
import win32gui

from rr import logger


def get_current_resolution() -> tuple[int, int]:
    width = win32api.GetSystemMetrics(0)
    height = win32api.GetSystemMetrics(1)
    return width, height


def ensure_scale_100():
    """Ensure Windows display scaling is set to 100% (96 DPI)."""
    key_path = r"Control Panel\Desktop"
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ | winreg.KEY_WRITE
        ) as key:
            try:
                current_dpi, _ = winreg.QueryValueEx(key, "LogPixels")
            except FileNotFoundError:
                current_dpi = 96

            if current_dpi == 96:
                logger.info("Display scaling already at 100%")
                return

            winreg.SetValueEx(key, "LogPixels", 0, winreg.REG_DWORD, 96)
            logger.info(
                f"Display scaling changed from {round(current_dpi / 96 * 100)}% to 100%. "
                "A sign-out/restart may be required for full effect."
            )
    except OSError as e:
        logger.error(f"Failed to set display scaling: {e}")


def get_supported_resolutions() -> list[tuple[int, int]]:
    """Return a sorted list of unique supported resolutions."""
    modes: set[tuple[int, int]] = set()
    i = 0
    while True:
        try:
            dm = win32api.EnumDisplaySettings(None, i)
        except win32api.error:
            break
        modes.add((dm.PelsWidth, dm.PelsHeight))
        i += 1
    return sorted(modes)


def change_resolution(width: int, height: int):
    current_w, current_h = get_current_resolution()
    if width == current_w and height == current_h:
        logger.info(f"Already at {width}x{height}")
        return
    supported = get_supported_resolutions()
    if (width, height) not in supported:
        logger.error(
            f"{width}x{height} is not supported. Supported resolutions: {supported}"
        )
        return
    dm = win32api.EnumDisplaySettings(None, win32con.ENUM_CURRENT_SETTINGS)
    dm.PelsWidth = width
    dm.PelsHeight = height
    result = win32api.ChangeDisplaySettings(dm, 0)  # type: ignore[arg-type]
    if result == 0:
        logger.info(f"Resolution changed to {width}x{height}")
    else:
        logger.error(f"Failed to change resolution (error code: {result})")


def arrange_window(window_title: str, placement: int):
    width: int = win32api.GetSystemMetrics(0)  # monitor width
    height: int = win32api.GetSystemMetrics(1)  # monitor height
    max_rows = max(1, height // 834)
    cols = width // 482
    row = (int(placement) - 1) // cols
    col = (int(placement) - 1) % cols
    hwnd = win32gui.FindWindow(None, window_title)
    if hwnd:
        row = min(max_rows - 1, row)
        win32gui.SetWindowPos(
            hwnd, None, col * 482, row * 834, -1, -1, win32con.SWP_NOSIZE
        )
