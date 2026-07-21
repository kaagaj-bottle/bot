from cv2.typing import MatLike

from rr.constants import AVAILABLE_TRESURE_MAP_COLOR, WHITE
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect


def get_available_treasure_maps(img: MatLike) -> list[tuple[Rect, float]]:
    return get_objects(
        img, AVAILABLE_TRESURE_MAP_COLOR, roi=RECTANGLES["treasure_maps"]
    )


def get_selected_treasure_maps(img: MatLike) -> list[tuple[Rect, float]]:
    return get_objects(img, WHITE, roi=RECTANGLES["treasure_maps"], min_area=2500)


def get_available_clan_treasure_maps(img: MatLike) -> list[tuple[Rect, float]]:
    return get_objects(
        img, AVAILABLE_TRESURE_MAP_COLOR, roi=RECTANGLES["clan_treasure_maps"]
    )


def get_selected_clan_treasure_maps(img: MatLike) -> list[tuple[Rect, float]]:
    return get_objects(img, WHITE, roi=RECTANGLES["clan_treasure_maps"], min_area=2500)
