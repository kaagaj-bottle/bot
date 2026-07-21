from typing import List

import numpy as np
import numpy.typing as npt
from cv2.typing import MatLike
from websocket import WebSocket

from rr.controls.web_controls import click
from rr.vision.texts import get_text_has_color
from rr.vision.types import Rect, Text


def click_on_rect(
    ws: WebSocket,
    rect: Rect,
    offset: tuple[int, int] = (0, 0),
    delay: float = 5,
) -> None:
    off_x, off_y = offset
    x, y, w, h = rect
    x += w // 2
    y += h // 2
    click(ws, (x + off_x, y + off_y), delay)


def click_on_text(ws: WebSocket, texts: List[Text], delay: float = 5):
    if texts:
        click_on_rect(ws, texts[0].rect, delay=delay)


def click_on_text_with_color(
    ws: WebSocket,
    texts: list[Text],
    img: MatLike,
    color: npt.NDArray[np.uint8],
    threshold: int = 0,
    offset: tuple[int, int] = (0, 0),
    delay: int = 5,
):
    """
    Clicks on the first text that matches the target
    and has the at least 1 pixel of specific color
    """
    for t in texts:
        if get_text_has_color(img, t, color, threshold=threshold):
            click_on_rect(ws, t.rect, offset, delay=delay)
            return True
    return False
