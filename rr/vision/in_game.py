import cv2
import numpy as np
from cv2.typing import MatLike

from rr.constants import MANA_BOTTLE_COLOR, WHITE
from rr.labels import RECTANGLES
from rr.vision.hash_match import match_hash
from rr.vision.shortcuts import get_objects
from rr.vision.utils import crop, get_rect_by_percent, in_range_loose

CHAT_IMG_HSH = np.array([127, 255, 255, 255, 131, 191, 48, 32], dtype=np.uint8)


def get_is_in_game(img: MatLike) -> bool:
    # the icon is always in the bot right corner
    # crop image to optimize performance
    # takes 0.16ms to execute
    rect = get_rect_by_percent(img, 60, 100, 85, 100)
    img = crop(img, rect)
    threshed_img = in_range_loose(img, WHITE, 10)
    cnts, _ = cv2.findContours(threshed_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cnts:
        x, y, w, h = cv2.boundingRect(c)
        area = cv2.contourArea(c)
        chat_img: MatLike = threshed_img[y : y + h, x : x + w]
        if area > 500 and match_hash(chat_img, CHAT_IMG_HSH):
            return True
    return False


def get_is_heart(img: MatLike):
    """
    Returns if there is a heart in screen that only shows in game
    This is an alternate way to check if screen is in game
    In tutorial, there is no chat icon on bottom left
    """
    x, y, _, _ = RECTANGLES["heart1"]
    color = img[y, x]
    return tuple(color) in [
        (63, 3, 255),  # red color
        (31, 1, 127),  # red color with shadow (tutorial)
    ]


def get_is_mana_bottle(img: MatLike):
    # checks for mana bottle
    # it is always present in game
    # if this is present we are surely inside a game
    # takes 0.016ms to execute
    return bool(
        get_objects(img, MANA_BOTTLE_COLOR, roi=RECTANGLES["mana_bottle"], min_area=5)
    )
