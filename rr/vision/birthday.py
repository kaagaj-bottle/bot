from cv2.typing import MatLike

from rr.constants import GREEN_NOTIF_BADGE_COLOR, YELLOW_NOTIF_BADGE_COLOR
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect


def get_is_birthday_notif(img: MatLike) -> bool:
    # takes 0.05ms to execute
    # ref [rr/assets/test_images/birthday0.png]
    roi = RECTANGLES["birthday_notif"]
    green = get_objects(img, GREEN_NOTIF_BADGE_COLOR, roi=roi, min_area=100, dilate=2)
    yellow = get_objects(img, YELLOW_NOTIF_BADGE_COLOR, roi=roi, min_area=100, dilate=2)
    return bool(green + yellow)


def get_birthday_rewards(img: MatLike) -> list[tuple[Rect, float]]:
    # takes 0.05ms to execute
    # ref [rr/assets/test_images/birthday2.png]
    return get_objects(
        img,
        GREEN_NOTIF_BADGE_COLOR,
        roi=RECTANGLES["birthday_rewards"],
        min_area=100,
        dilate=2,
    )
