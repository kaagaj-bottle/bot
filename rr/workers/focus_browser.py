import win32con
import win32gui

from rr import logger


def focus_browser(title: str):
    """
    brings browser to the front
    """
    hwnd = win32gui.FindWindow(None, title)
    if hwnd == 0:
        logger.error("Browser not found...")
        return

    logger.info("Focusing on brower of this")
    # bring to front using "always on top"
    win32gui.SetWindowPos(
        hwnd,
        win32con.HWND_TOPMOST,  # put on top
        0,
        0,
        0,
        0,
        win32con.SWP_NOMOVE | win32con.SWP_NOSIZE,
    )

    # remove "always on top" after bringing to front
    win32gui.SetWindowPos(
        hwnd,
        win32con.HWND_NOTOPMOST,  # put back to normal z-order
        0,
        0,
        0,
        0,
        win32con.SWP_NOMOVE | win32con.SWP_NOSIZE,
    )
