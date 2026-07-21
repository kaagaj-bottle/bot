from cv2.typing import MatLike

from rr.constants import (
    DRAGON_RIFT_EYE,
    DRAGON_RIFT_OUTLINE,
    DRAGON_RIFT_WING,
    RIFT_SPELL_COLOR,
    SPELL_SELECT,
)
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect


def get_is_dragon_rift(img: MatLike) -> bool:
    # there is an eye on top left corner
    # using it to identify if it is dragon rift screen
    # takes 0.02 ms to execute
    return bool(get_objects(img, DRAGON_RIFT_EYE, roi=RECTANGLES["rift"], min_area=15))


def get_is_wing_avail(img: MatLike) -> bool:
    # checks if last wing is available
    # takes 0.02 ms to execute
    return bool(
        get_objects(img, DRAGON_RIFT_WING, roi=RECTANGLES["last_wing"], min_area=7)
    )


def get_rift_level(img: MatLike) -> list[tuple[Rect, float]] | None:
    # [ref: rr/assets/test_images/clan6.png]
    # detects if green up or down arrow are present in clan screen
    # takes 0.03 ms to execute
    for key in ("rift_1", "rift_2"):
        if objs := get_objects(
            img, DRAGON_RIFT_OUTLINE, roi=RECTANGLES[key], min_area=7
        ):
            return objs


def get_rift_spell_select(img: MatLike) -> bool:
    return bool(
        get_objects(img, SPELL_SELECT, roi=RECTANGLES["spell_select"], min_area=20)
    )


def get_rift_open_spell(img: MatLike) -> bool:
    return bool(
        get_objects(img, RIFT_SPELL_COLOR, roi=RECTANGLES["rift_spell"], min_area=5)
    )
