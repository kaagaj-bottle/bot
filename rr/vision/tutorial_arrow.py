import math

import cv2
from cv2.typing import MatLike

from rr.constants import TUTORIAL_ARROW_COLOR
from rr.vision.utils import draw_arrow, get_cnt_centroid, in_range_loose


def get_tutorial_arrow(
    img: MatLike,
) -> tuple[tuple[int, int], tuple[int, int]]:
    img = in_range_loose(img, TUTORIAL_ARROW_COLOR)
    cnts, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if len(cnts) < 3:
        return (-1, -1), (-1, -1)
    cnts = list(cnts)
    cnts.sort(key=lambda c: cv2.contourArea(c), reverse=True)
    arrow_head_cnt = cnts[0]

    remaining_cnts = cnts[1:]
    remaining_cnts.sort(
        key=lambda c: math.dist(get_cnt_centroid(c), get_cnt_centroid(arrow_head_cnt)),
        reverse=True,
    )
    arrow_base_cnt = remaining_cnts[0]  # largest distance from arrow head
    return get_cnt_centroid(arrow_base_cnt), get_cnt_centroid(arrow_head_cnt)


def draw_tutorial_arrow(img: MatLike, arrow: tuple[tuple[int, int], tuple[int, int]]):
    if arrow[0][0] >= 0:
        draw_arrow(img, arrow[0], arrow[1])
