from cv2.typing import MatLike

from rr.constants import WATCH_AD_BUTTON_COLOR
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect
from rr.vision.utils import vh, vw


def get_ads(img: MatLike) -> list[tuple[Rect, float]]:
    roi = 0, vh(img, 50), vw(img, 100), vh(img, 50)
    return get_objects(
        img,
        WATCH_AD_BUTTON_COLOR,
        templates=["ads0"],
        hash_threshold=15,
        roi=roi,
    )
