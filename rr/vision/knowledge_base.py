from typing import List

from cv2.typing import MatLike

from rr.constants import MORE_KNOWLEDGE, NEW_KNOWLEDGE, WHITE
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect


def get_right_arrows(img: MatLike):
    objs = get_objects(
        img, WHITE, templates=["arrow_right"], color_threshold=0, min_area=100
    )
    return objs


def get_new_knowledge(img: MatLike) -> List[tuple[Rect, float]]:
    # takes 0.1ms to execute
    return get_objects(img, NEW_KNOWLEDGE, roi=RECTANGLES["new_knowledge"], min_area=50)


def get_more_knowledge(img: MatLike) -> List[tuple[Rect, float]]:
    # takes 0.05ms to execute
    return get_objects(
        img, MORE_KNOWLEDGE, roi=RECTANGLES["new_knowledge"], min_area=30
    )
