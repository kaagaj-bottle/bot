import cv2
import numpy as np
from cv2.typing import MatLike

from rr.vision.types import NavItem, NavItemChoices
from rr.vision.utils import draw_text_with_background, in_range_loose, vh

NAV: list[NavItemChoices] = ["store", "cards", "battle", "clan", "event"]


def get_nav(img: MatLike):
    color = np.array([77, 38, 0], np.uint8)  # dark blue
    img_cropped: MatLike = img[-1:, :]  # last row of image
    img_threshed = in_range_loose(img_cropped, color)
    cnts = cv2.findContours(img_threshed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    dividers = [cv2.boundingRect(c)[0] for c in cnts]
    dividers.sort()
    y = vh(img, 88)
    h = vh(img, 12)
    rects = [(x, y, x1 - x, h) for x, x1 in zip(dividers, dividers[1:])]
    if len(rects) != len(NAV):
        out: list[NavItem] = []
        return out

    # ratio of individual nav width with total width, used to detect
    # bad nav detection
    w = img_cropped.shape[1]
    nav_w_ratio = [r[2] / w for r in rects]
    if any(r < 0.1 or r > 0.3 for r in nav_w_ratio):
        out: list[NavItem] = []
        return out

    widths = [r[2] for r in rects]
    max_w = max(widths)
    max_idx = widths.index(max_w)  # max width is the selected nav
    out = [
        NavItem(name=NAV[i], selected=i == max_idx, rect=r) for i, r in enumerate(rects)
    ]
    return out


def draw_nav(img: MatLike, navs: list[NavItem]):
    for nav in navs:
        color = (0, 255, 0)
        x, y, w, h = nav.rect
        cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
        draw_text_with_background(img, nav.name, (x, y), color)
        if nav.selected:
            draw_text_with_background(img, "selected", (x, y + 12), color)
