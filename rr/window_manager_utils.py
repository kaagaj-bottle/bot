import re

import win32con
import win32gui

from rr import logger
from rr.constants import SCREEN_RESOLUTION
from rr.models import BotConfig
from rr.utils.window_arrangement import get_current_resolution
from rr.window.exceptions import WindowNotFoundError


def get_browser_bot_title_pair() -> list[tuple[str, str]]:
    """
    find all windows titled 'digit:email' (browsers) and 'digit - email' (bots),
    return pairs (browser_title, bot_title) where both share the same email.
    """

    # precompile regexes
    email = r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"
    browser_re = re.compile(rf"^\d+\s*:\s*{email}.*\bBrave\b", re.IGNORECASE)
    bot_re = re.compile(rf"^\d+\s*-\s*{email}\s*$", re.IGNORECASE)
    email_re = re.compile(email, re.IGNORECASE)

    # collect all window titles
    titles: list[str] = []
    win32gui.EnumWindows(
        lambda hwnd, _: (
            titles.append(title) if (title := win32gui.GetWindowText(hwnd)) else None
        ),
        None,
    )

    browser: dict[str, str] = {}
    bot: dict[str, str] = {}

    for title in titles:
        email_match = email_re.search(title)
        if not email_match:
            continue
        email = email_match.group()

        if browser_re.match(title):
            browser[email] = title
        elif bot_re.match(title):
            bot[email] = title

    # match pairs by email
    pairs = [(browser[email], bot[email]) for email in browser.keys() & bot.keys()]

    return pairs


def focus_window(title: str, x: int, y: int, behind: bool = False):
    hwnd = win32gui.FindWindow(None, title)
    if hwnd == 0:
        raise WindowNotFoundError(f"Window: {title} not found. Skipping...")

    # safer flags: don't resize, don't steal focus
    flags = win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE

    if behind:
        # Move + send to back
        win32gui.SetWindowPos(
            hwnd,
            win32con.HWND_BOTTOM,
            x,
            y,
            0,
            0,
            flags,
        )
    else:
        win32gui.SetWindowPos(
            hwnd,
            win32con.HWND_TOPMOST,
            x,
            y,
            0,
            0,
            flags,
        )
        win32gui.SetWindowPos(
            hwnd,
            win32con.HWND_NOTOPMOST,
            x,
            y,
            0,
            0,
            flags,
        )


def position_browser(config: BotConfig):
    """Position browser window at a fixed location based on worker number.
    4 browsers per row, 500px apart, rows 800px apart, starting at x=276.
    """
    res = get_current_resolution()
    if not res == SCREEN_RESOLUTION:
        logger.info(f"Skipping browser positioning, incorrect screen solution: {res}")
        return
    try:
        worker = int(config.worker)
        browser_title = f"{config.title} - Brave"
        col = (worker - 1) % 4
        row = (worker - 1) // 4
        x = 276 + col * 500
        y = row * 800
        focus_window(browser_title, x, y)
    except ValueError:
        logger.error(f"Unable to parse worker: {config.worker}")


def focus_browser_bot(browser_title: str, bot_title: str):
    focus_window(browser_title, 276, 0)
    restore_window(bot_title)
    focus_window(bot_title, 776, 0)


def minimize_window(title: str):
    hwnd = win32gui.FindWindow(None, title)
    if hwnd == 0:
        raise WindowNotFoundError(f"Window: {title} not found. Skipping...")
    win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)


def restore_window(title: str):
    hwnd = win32gui.FindWindow(None, title)
    if hwnd == 0:
        raise WindowNotFoundError(f"Window: {title} no found. Skipping...")
    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    win32gui.SetForegroundWindow(hwnd)


def stack_browsers(browser_bot_title_pairs: list[tuple[str, str]]):
    start_x_base = 276
    start_y_base = 0

    for idx, (browser_title, bot_title) in enumerate(browser_bot_title_pairs):
        row = idx // 4
        col = idx % 4

        x = start_x_base + col * 500
        y = start_y_base + row * 800

        focus_window(browser_title, x, y)
        minimize_window(bot_title)
