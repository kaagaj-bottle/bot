import hashlib

import cv2
import numpy as np
import numpy.typing as npt
from cv2.typing import MatLike

from rr.vision.types import Rect


def crop_borders(img: MatLike, border: int = 1) -> MatLike:
    # remove border from all sides
    cropped_img: MatLike = img[border:-border, border:-border]
    return cropped_img


def crop(img: MatLike, rect: tuple[int, int, int, int]) -> MatLike:
    x, y, w, h = rect
    cropped_img: MatLike = img[y : y + h, x : x + w]
    return cropped_img


def vw(img: MatLike, value: int) -> int:
    """
    Relative to 1% of the width of the viewport
    """
    _, w, _ = img.shape
    return int(w * value / 100)


def vh(img: MatLike, value: int) -> int:
    """
    Relative to 1% of the height of the viewport
    """
    h, _, _ = img.shape
    return int(h * value / 100)


def get_rect_by_percent(img: MatLike, x: int, x1: int, y: int, y1: int) -> Rect:
    """
    :returns: rectangle computed using
    x, x1 percentage of width and
    y, y1 percentage of height
    """
    h, w, _ = img.shape
    x = int(x * w / 100)
    y = int(y * h / 100)
    x1 = int(x1 * w / 100)
    y1 = int(y1 * h / 100)
    return (x, y, x1 - x, y1 - y)


def draw_text_with_background(
    img: MatLike,
    text: str,
    loc: tuple[int, int],
    color: tuple[int, int, int] = (0, 255, 0),
    background_color: tuple[int, int, int] = (0, 0, 0),
    font_face: int = 1,
    font_scale: float = 1,
    thickness: int = 1,
):
    x, y = loc
    txt = text.replace("\n", " ")
    txt_size, _ = cv2.getTextSize(txt, font_face, font_scale, thickness)
    t_w, t_h = txt_size
    t_x, t_y = x, y + t_h
    overflow_x = t_x + t_w - img.shape[1]  # prevent text from overflow in x
    if overflow_x > 0:
        t_x = max(0, t_x - overflow_x)  # make sure x is at least 0
    b_x, b_y = t_x, t_y - t_h
    cv2.rectangle(img, (b_x, b_y), (b_x + t_w, b_y + t_h), background_color, -1)
    cv2.putText(img, txt, (t_x, t_y), font_face, font_scale, color, thickness)


def in_range_loose(img: MatLike, color: MatLike, threshold: int = 10) -> MatLike:
    # loosly check if color is in img
    # convert to int16 to avoid overflow
    lowerb = color.astype(np.int16) - threshold
    upperb = color.astype(np.int16) + threshold
    return cv2.inRange(img, lowerb, upperb)


def get_color_as_img(color: npt.NDArray[np.uint8], size: tuple[int, int] = (100, 100)):
    img = np.array([[color]], np.uint8)
    img = cv2.resize(img, size)
    return img


def get_common_pixel_count(img1: MatLike, img2: MatLike):
    """
    :returns: number of pixels common in both images
    """
    common = cv2.bitwise_and(img1, img2)
    score = cv2.countNonZero(common)
    return score


def get_cnt_centroid(cnt: MatLike):
    m = cv2.moments(cnt)
    if m["m00"] == 0:  # ZeroDivisionError handling
        return int(cnt[0][0][0]), int(cnt[0][0][1])
    cx = int(m["m10"] / m["m00"])
    cy = int(m["m01"] / m["m00"])
    return cx, cy


def draw_arrow(img: MatLike, p1: tuple[int, int], p2: tuple[int, int]):
    x, y = p1
    x1, y1 = p2
    # chebyshev distance
    arrow_length = max(abs(x1 - x), abs(y1 - y))
    if arrow_length == 0:
        return
    # tip length is based on arrow length
    # making big arrows for big distances
    # this step makes the arrow tip lenght
    # constant
    tip_length = 20 / arrow_length
    cv2.arrowedLine(
        img,
        p1,
        p2,
        (0, 0, 255),
        5,
        line_type=cv2.LINE_8,
        tipLength=tip_length,
    )


def get_img_hash(img: MatLike):
    return hashlib.md5(img.tobytes()).hexdigest()
