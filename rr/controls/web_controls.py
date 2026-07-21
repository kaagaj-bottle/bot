import math
import time

from websocket import WebSocket

from rr.utils.web_command import send_command_web


def click(ws: WebSocket, loc: tuple[int, int], delay: float = 5):
    delay = delay / 1000
    x, y = loc
    send_command_web(
        ws,
        "Input.dispatchMouseEvent",
        {"type": "mouseMoved", "x": x, "y": y, "pointerType": "mouse"},
    )

    send_command_web(
        ws,
        "Input.dispatchMouseEvent",
        {
            "type": "mousePressed",
            "x": x,
            "y": y,
            "button": "left",
            "pointerType": "mouse",
        },
    )
    time.sleep(delay)
    send_command_web(
        ws,
        "Input.dispatchMouseEvent",
        {
            "type": "mouseReleased",
            "x": x,
            "y": y,
            "button": "left",
            "pointerType": "mouse",
        },
    )


def press_enter(ws: WebSocket):
    send_command_web(
        ws,
        "Input.dispatchKeyEvent",
        {"type": "keyDown", "text": "\r", "windowsVirtualKeyCode": 13},
    )
    send_command_web(
        ws,
        "Input.dispatchKeyEvent",
        {"type": "keyUp", "text": "\r", "windowsVirtualKeyCode": 13},
    )


def write(ws: WebSocket, text: str):
    for c in text:
        send_command_web(ws, "Input.dispatchKeyEvent", {"type": "keyDown", "text": c})
        send_command_web(ws, "Input.dispatchKeyEvent", {"type": "keyUp", "text": c})


def swipe(
    ws: WebSocket,
    loc1: tuple[int, int],
    loc2: tuple[int, int],
    duration: float = 100,
    step_size: int = 20,
) -> None:
    duration = duration / 1000
    # move the mouse to loc1
    # dispatch mousePressed
    # move the mouse to loc2 in steps
    # esnure mouse is at loc2
    # dispatch mouseReleased

    x1, y1 = loc1
    x2, y2 = loc2

    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist // step_size))
    delay = duration / steps

    send_command_web(
        ws,
        "Input.dispatchMouseEvent",
        {"type": "mouseMoved", "pointerType": "mouse", "x": x1, "y": y1},
    )
    send_command_web(
        ws,
        "Input.dispatchMouseEvent",
        {
            "type": "mousePressed",
            "pointerType": "mouse",
            "x": x1,
            "y": y1,
            "button": "left",
            "clickCount": 1,
        },
    )
    for i in range(1, steps + 1):
        x = int(x1 + (x2 - x1) * i / steps)
        y = int(y1 + (y2 - y1) * i / steps)
        send_command_web(
            ws,
            "Input.dispatchMouseEvent",
            {"type": "mouseMoved", "pointerType": "mouse", "x": x, "y": y},
        )
        time.sleep(delay)

    send_command_web(
        ws,
        "Input.dispatchMouseEvent",
        {"type": "mouseMoved", "pointerType": "mouse", "x": x2, "y": y2},
    )
    send_command_web(
        ws,
        "Input.dispatchMouseEvent",
        {
            "type": "mouseReleased",
            "pointerType": "mouse",
            "x": x2,
            "y": y2,
            "button": "left",
        },
    )


def swipe_and_stop(
    ws: WebSocket, loc1: tuple[int, int], loc2: tuple[int, int], duration: int = 100
):
    swipe(ws, loc1, loc2, duration)


def scroll_down(
    ws: WebSocket,
    loc: tuple[int, int] = (250, 350),
    dist: int = 100,
    duration: int = 600,
):
    start = loc
    end = (loc[0], loc[1] - dist)
    swipe(ws, start, end, duration)


def scroll_up(
    ws: WebSocket,
    loc: tuple[int, int] = (250, 350),
    dist: int = 100,
    duration: int = 600,
):
    start = loc
    end = (loc[0], loc[1] + dist)
    swipe(ws, start, end, duration)
