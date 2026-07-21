from functools import partial
from typing import List

from cv2.typing import MatLike

from rr.constants import (
    COLLECT_EXPEDITION,
    EXPEDITION_AVAILABLE,
    GREEN_NOTIF_BADGE_COLOR,
    PURPLE_NOTIF_BADGE_COLOR,
    RED_NOTIF_BADGE_COLOR,
    YELLOW_NOTIF_BADGE_COLOR,
)
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect
from rr.vision.utils import vh, vw

get_notif = partial(get_objects, min_area=100, dilate=5)


def get_quest_notif_badges(img: MatLike) -> List[tuple[Rect, float]]:
    roi = RECTANGLES["quest_roi"]
    green = get_notif(img, GREEN_NOTIF_BADGE_COLOR, roi=roi)
    yellow = get_notif(img, YELLOW_NOTIF_BADGE_COLOR, roi=roi)
    purple = get_notif(img, PURPLE_NOTIF_BADGE_COLOR, roi=roi)
    return green + yellow + purple


def get_store_notif_badges(img: MatLike) -> List[tuple[Rect, float]]:
    roi = 0, vh(img, 85), vw(img, 25), vh(img, 10)
    green = get_notif(img, GREEN_NOTIF_BADGE_COLOR, roi=roi)
    red = get_notif(img, RED_NOTIF_BADGE_COLOR, roi=roi)
    purple = get_notif(img, PURPLE_NOTIF_BADGE_COLOR, roi=roi)
    yellow = get_notif(img, YELLOW_NOTIF_BADGE_COLOR, roi=roi)
    return green + red + purple + yellow


def get_store_chests_notif_badges(img: MatLike) -> List[tuple[Rect, float]]:
    # detects yellow notfi badges from chests section, see store2.png
    roi = 0, 0, vw(img, 100), vh(img, 80)
    return get_objects(img, YELLOW_NOTIF_BADGE_COLOR, roi=roi, min_area=150)


def get_mail_notif_badges(img: MatLike) -> List[tuple[Rect, float]]:
    return get_objects(
        img,
        YELLOW_NOTIF_BADGE_COLOR,
        roi=RECTANGLES["mail_badges"],
        min_area=150,
    )


def get_expedition_notif_badges(img: MatLike) -> list[tuple[Rect, float]]:
    roi = RECTANGLES["expedition_button_home"]
    return get_objects(
        img, color=EXPEDITION_AVAILABLE, roi=roi, min_area=60
    ) or get_objects(img, color=COLLECT_EXPEDITION, roi=roi)


def get_individual_quest_notif_badge(img: MatLike) -> List[tuple[Rect, float]]:
    # detects notification of each quest like clan or primary
    # takes 0.04ms to execute
    # ref [rr/assets/test_images/quests1.png]
    return get_objects(
        img,
        GREEN_NOTIF_BADGE_COLOR,
        roi=RECTANGLES["quests_notification"],
        min_area=10,
    )


def get_league_notif_badge(img: MatLike) -> bool:
    # detects notification of each quest like clan or primary
    # takes 0.04ms to execute
    # ref [rr/assets/test_images/home2.png]
    return bool(
        get_objects(
            img,
            GREEN_NOTIF_BADGE_COLOR,
            roi=RECTANGLES["league_reward_notif"],
            min_area=5,
        )
    )
