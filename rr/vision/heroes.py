import cv2
import numpy as np
from cv2.typing import MatLike

from rr.constants import (
    HERO_ABILITY_NOTIF,
    HERO_UPGRADED,
    NEW_HERO_ABILITY,
    YELLOW_NOTIF_BADGE_COLOR,
)
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects, get_objects_in_threshed_img
from rr.vision.types import Rect


def get_is_hero_ability_avail(img: MatLike) -> bool:
    # checks if hero abilities can be upgraded
    # there will be green or yellow notification in abilities button
    # takes 0.03ms to execute
    # ref [rr/assets/test_images/tutorial4.png]
    return bool(
        get_objects(
            img, YELLOW_NOTIF_BADGE_COLOR, min_area=50, roi=RECTANGLES["hero_abilities"]
        )
        or get_objects(
            img, HERO_ABILITY_NOTIF, 10, min_area=50, roi=RECTANGLES["hero_abilities"]
        )
    )


def get_is_new_ability_avail(img: MatLike) -> Rect | None:
    # checks if new abilities are available
    # there will be green or text with yellow bg notification in abilities
    # takes 0.06ms to execute
    # ref [rr/assets/test_images/cards13.png]
    values = get_objects(
        img, NEW_HERO_ABILITY, min_area=250, roi=RECTANGLES["new_hero_abilities"]
    ) or get_objects(
        img, HERO_ABILITY_NOTIF, 10, min_area=150, roi=RECTANGLES["new_hero_abilities"]
    )
    return values[-1][0] if values else None


def get_is_hero_upgraded(img: MatLike) -> bool:
    # this detects the hero upgraded screen
    # takes 0.8ms to execute
    # ref [rr/assets/test_images/cards14.png]
    return bool(get_objects(img, HERO_UPGRADED, 10, min_area=500))


def get_first_hero(img: MatLike) -> Rect | None:
    # get position of first hero in hero tab, to open that card
    # takes 0.8ms to execute
    # ref [rr/assets/test_images/cards12.png]
    c1 = np.array([90, 50, 15])
    c2 = np.array([190, 110, 25])
    threshed = cv2.inRange(img, c1, c2)
    mask = cv2.bitwise_not(threshed)
    objs = get_objects_in_threshed_img(mask, roi=RECTANGLES["first_hero"], min_area=200)
    objs = [((x, y, w, h), score) for (x, y, w, h), score in objs]
    return objs[-1][0] if objs else None
