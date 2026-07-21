from typing import Optional

import cv2
import numpy as np
from cv2.typing import MatLike

from rr.constants import BOTTOM_HAND_COLOR, EXP_TUT, FACTION_SELECT_YELLOW, WHITE
from rr.labels import RECTANGLES
from rr.vision.types import Rect
from rr.vision.utils import crop, in_range_loose


def get_is_tutorial_msg(img: MatLike):
    img = cv2.inRange(img, WHITE, WHITE)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (305, 1))
    img = cv2.erode(img, kernel)
    cnts = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]

    # here we are trying to match contour to
    # rr/assets/templates/tutorial_bubble.png
    for cnt in cnts:
        area = cv2.contourArea(cnt)
        if area < 500:
            continue
        x, y, w, h = cv2.boundingRect(cnt)
        max_area = (w - 1) * (h - 1)
        area_covered = area / max_area
        if area_covered < 0.90:  # most of the area is white
            continue

        cropped_img: MatLike = img[y : y + h, x : x + w]

        cropped_img = cv2.dilate(cropped_img, np.ones((3, 3), np.uint8))
        # check if bot left and bot right is False
        if not cropped_img[-1][0] or not cropped_img[-1][-1]:
            continue

        return True
    return False


def get_tutorial_hand(img: MatLike):
    # color of lower part of the hand gloves
    img = in_range_loose(img, BOTTOM_HAND_COLOR, 5)
    img = cv2.dilate(img, np.ones((2, 2), np.uint8))
    cnts = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]

    max_rect = None
    max_area = 0

    for cnt in cnts:
        cnt_area = cv2.contourArea(cnt)
        if cnt_area < 25:
            continue
        x, y, w, h = cv2.boundingRect(cnt)
        if w > 50:
            continue
        if cnt_area > max_area:
            max_area = cnt_area
            max_rect = (x, y, w, h)

    # returns the contour with max area
    # which satisifies above constraints
    return max_rect


def get_faction_tutorial(img: MatLike):
    # returns the faction tutorial button's rect
    # if yellow pixels indicate it's visible
    # Preview [docs\tutorial.png]
    button = RECTANGLES["faction_tutorial_button"]
    cropped = crop(img, button)
    threshed = in_range_loose(cropped, FACTION_SELECT_YELLOW, threshold=5)
    count = cv2.countNonZero(threshed)
    if 1200 < count:
        return button

    return None


def get_is_tutorial_expedition(img: MatLike) -> bool:
    # takes 0.01ms to execute
    # ref [rr/assets/test_images/tutorial6.png]
    cropped = crop(img, RECTANGLES["hero_choice"])
    threshed = in_range_loose(cropped, EXP_TUT, 5)
    if 320 < cv2.countNonZero(threshed) < 350:
        return True
    return False


def draw_tutorial_hand(img: MatLike, rect: Optional[Rect]):
    if rect:
        x, y, _, _ = rect
        cv2.drawMarker(img, (x, y), (0, 255, 0), cv2.MARKER_TILTED_CROSS, 20, 2)
