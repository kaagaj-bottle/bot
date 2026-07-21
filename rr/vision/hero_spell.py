from typing import Optional

import cv2
import numpy as np
from cv2.typing import MatLike

from rr.vision.shortcuts import get_objects
from rr.vision.types import HeroSpell
from rr.vision.utils import draw_text_with_background, vh, vw


def get_hero_spell(img: MatLike) -> Optional[HeroSpell]:
    # crops bottom right corner, 25% of screen width
    w = h = vw(img, 25)
    x = vw(img, 100) - w
    y = vh(img, 100) - w
    img = img[y : y + h, x : x + w]

    color = np.array([0, 169, 255])  # yellow hero bar color
    objs = get_objects(img, (color), dilate=15)
    if objs == []:
        return None
    x1, y1, w1, h1 = objs[0][0]
    output = HeroSpell(rect=(x + x1, y + y1, w1, h1))

    # if hero bar bg color is not found then spell is ready
    bg_color = np.array([27, 28, 49])  # hero bar bg color
    bg_objs = get_objects(img, (bg_color), color_threshold=0, min_area=2)
    if not bg_objs:
        output.is_ready = True

    return output


def draw_hero_spell(img: MatLike, hero_spell: Optional[HeroSpell]) -> None:
    if hero_spell:
        x, y, w, h = hero_spell.rect
        color = (0, 255, 0) if hero_spell.is_ready else (0, 0, 255)
        cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
        draw_text_with_background(img, "hero_spell", (x, y - 12), color)
