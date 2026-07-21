from typing import List

import cv2
import numpy as np
from cv2.typing import MatLike

from rr.constants import ADD_EXPEDITION_HERO, EXPEDITION_AVAILABLE
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects, get_objects_in_threshed_img
from rr.vision.types import Rect


def get_add_expedition_hero(img: MatLike) -> List[tuple[Rect, float]]:
    # returns rectangle to add hero in expedition
    # ref img: # ref: rr\assets\test_images\expedition3.png
    # takes 0.05ms to execute
    return get_objects(
        img,
        ADD_EXPEDITION_HERO,
        roi=RECTANGLES["add_expedition_hero"],
        min_area=200,
    )


def get_first_exp_hero(img: MatLike) -> Rect | None:
    # get position of first hero, choice of hero modal in expedition
    # takes 0.6ms to execute
    # ref [rr\assets\test_images\expedition4.png]
    # tutorial ref [rr\assets\test_images\expedition6.png]
    c1 = np.array([110, 110, 110])
    c2 = np.array([241, 237, 224])
    threshed = cv2.inRange(img, c1, c2)
    mask = cv2.bitwise_not(threshed)
    objs = get_objects_in_threshed_img(
        mask, roi=RECTANGLES["expedition_heroes"], min_area=250
    )
    objs = [((x, y, w, h), score) for (x, y, w, h), score in objs]
    return objs[-1][0] if objs else None


def get_expedition(img: MatLike) -> List[tuple[Rect, float]]:
    # takes 1.2ms to execute
    # ref [rr\assets\test_images\expedition7.png]
    return get_objects(
        img,
        EXPEDITION_AVAILABLE,
        min_area=120,
    )
