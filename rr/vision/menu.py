from typing import List

from cv2.typing import MatLike

from rr.constants import GIFT, YELLOW_NOTIF_BADGE_COLOR
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect


def get_menu_notifs_badge(img: MatLike) -> List[tuple[Rect, float]]:
    # takes 0.1ms to execute
    # ref : rr/assets/test_images/home7.png
    # ref : rr/assets/test_images/home8.png
    return get_objects(
        img,
        YELLOW_NOTIF_BADGE_COLOR,
        roi=RECTANGLES["menu_notification_badge"],
        min_area=35,
    ) or get_objects(
        img,
        GIFT,
        roi=RECTANGLES["menu_notification_badge"],
        min_area=10,
    )


def get_community_notifs_badge(img: MatLike) -> List[tuple[Rect, float]]:
    # takes 0.03ms to execute
    # ref : rr/assets/test_images/menu.png
    return get_objects(
        img,
        YELLOW_NOTIF_BADGE_COLOR,
        roi=RECTANGLES["community_notification_badge"],
        min_area=10,
    )


def get_knowledge_base_notifs_badge(
    img: MatLike,
) -> List[tuple[Rect, float]]:
    # takes 0.03ms to execute
    # ref : rr/assets/test_images/menu.png
    return get_objects(
        img,
        YELLOW_NOTIF_BADGE_COLOR,
        roi=RECTANGLES["knowledge_base_notification_badge"],
        min_area=5,
    )


def get_settings_notifs_badge(img: MatLike) -> bool:
    # takes 0.03ms to execute
    # ref : rr/assets/test_images/menu.png
    return bool(
        get_objects(
            img,
            GIFT,
            roi=RECTANGLES["settings_notification_badge"],
            min_area=20,
        )
    )
