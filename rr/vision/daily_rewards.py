from cv2.typing import MatLike

from rr.constants import DAILY_UNLOCK
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects


def get_is_daily_rewards_frozen(img: MatLike):
    return bool(
        get_objects(img, DAILY_UNLOCK, roi=RECTANGLES["daily_unlock"], min_area=10)
    )
