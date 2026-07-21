from typing import List

from cv2.typing import MatLike

from rr.constants import CLOSE_BUTTON_COLOR
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect
from rr.vision.utils import vh, vw


def get_close_button(img: MatLike) -> List[tuple[Rect, float]]:
    w = vw(img, 20)  # 20% screen width, top right corner
    x = vw(img, 78)
    h = vh(img, 50)
    return get_objects(
        img,
        CLOSE_BUTTON_COLOR,
        min_area=500,
        color_threshold=20,
        roi=(x, 0, w, h),
    )
