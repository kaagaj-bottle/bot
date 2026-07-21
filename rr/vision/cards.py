from functools import partial

import cv2
import numpy as np
from cachetools import LFUCache
from cv2.typing import MatLike
from diff_ocr.exceptions import DiffOCRError
from numpy.typing import NDArray

from rr.constants import (
    ASSETS_DIR,
    CARD_COUNT,
    CARD_INFO_BUTTON,
    CARD_INFO_BUTTON_1,
    CARD_TALENT_ASCEND,
    STORE_TAB_ACTIVE_COLOR,
    WHITE,
)
from rr.labels import RECTANGLES
from rr.vision.hash_match import compute_hash
from rr.vision.hist import get_hist, get_hist_by_dir
from rr.vision.ocr import OCR
from rr.vision.shortcuts import get_objects
from rr.vision.types import Card, Rect
from rr.vision.utils import (
    crop,
    crop_borders,
    draw_text_with_background,
    in_range_loose,
)

# 64 = total number of cards as of Oct 2023
cache = LFUCache[tuple[int, ...], tuple[str, bool, float]](maxsize=64)


def get_card_unit_by_hist(img: MatLike):
    """Return unit_name, is_locked, score"""
    if img.size == 0:
        return "unknown", True, 1.0
    cache_key = tuple(compute_hash(img)[0])
    cache_value = cache.get(cache_key)
    if cache_value:
        return cache_value

    img_hsl = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    saturation = img_hsl[:, :, 1].mean()
    if saturation < 50:
        out = "unknown", True, 1.0
        cache[cache_key] = out
        return out

    dirname = ASSETS_DIR / "units50x50"
    hists = get_hist_by_dir(dirname, crop_border=4)
    hist = get_hist(img)

    scores = [
        (n, cv2.compareHist(hist, h, cv2.HISTCMP_BHATTACHARYYA)) for n, h in hists
    ]
    scores.sort(key=lambda x: x[1], reverse=False)
    out = scores[0][0], False, scores[0][1]
    cache[cache_key] = out
    return out


def get_details_btn(
    img: MatLike,
    icon_rect: Rect,
    details_h: int,
    lowerb: NDArray[np.uint8],
    upperb: NDArray[np.uint8],
):
    x, y, w, h = icon_rect
    cropped_img: MatLike = img[y + h : y + h + details_h, x : x + w]
    threshed_img = cv2.inRange(cropped_img, lowerb, upperb)
    cnts = cv2.findContours(threshed_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    rects = [cv2.boundingRect(c) for c in cnts]
    rects = [r for r in rects if r[2] * r[3] > 50]  # area
    rects.sort(key=lambda x: x[2] * x[3], reverse=True)
    rects = [(r[0], r[1], r[2], r[3]) for r in rects]
    if rects == []:
        return (-1, -1, -1, -1)
    x1, y1, w1, h1 = rects[0]
    return (x + x1, y + h + y1, w1, h1)


def get_card_by_icon_rect(img: MatLike, icon_rect: Rect, details_size: float = 0.5):
    """
    :param img: full image
    :param rect: rect of card icon
    :param details_size: size of details relative to card icon
    """
    x, y, w, h = icon_rect
    details_h = int(h * details_size)
    card_rect = (x, y, w, h + details_h)

    # card detection
    cropped_img: MatLike = img[y : y + h, x : x + w]
    # NOTE: don't crop more than 2 * min_height
    # min height is 50, so have to crop less than 25
    no_border_img = crop_borders(cropped_img, 20)
    if no_border_img.size == 0:
        return Card()
    name, is_locked, dist = get_card_unit_by_hist(no_border_img)

    # find if card has tick mark
    green = np.array([24, 247, 199])  # green tick mark color
    green_img = cv2.inRange(cropped_img, green, green)
    count = cv2.countNonZero(green_img)
    is_tick_mark = count > 10

    # find if card has green up arrow in top right side
    # it means it's talents can be ascended
    talent = in_range_loose(cropped_img, CARD_TALENT_ASCEND, 5)
    count = cv2.countNonZero(talent)
    is_talent_ascend = count > 20

    # info button detection
    info_rect = get_details_btn(
        img, icon_rect, details_h, CARD_INFO_BUTTON, CARD_INFO_BUTTON_1
    )
    # level up detection
    lowerb = np.array([15, 205, 130], dtype=np.uint8)  # green
    upperb = np.array([100, 250, 165], dtype=np.uint8)
    level_up_rect = get_details_btn(img, icon_rect, details_h, lowerb, upperb)
    is_level_up = level_up_rect[0] != -1

    # select button detection
    lowerb = np.array([21, 161, 252], dtype=np.uint8)  # orange
    upperb = np.array([24, 162, 253], dtype=np.uint8)
    select_rect = get_details_btn(img, icon_rect, details_h, lowerb, upperb)

    card = Card(
        unit_name=name,
        score=dist,
        rect=card_rect,
        is_level_up=is_level_up,
        level_up_rect=level_up_rect,
        is_locked=is_locked,
        is_tick_mark=is_tick_mark,
        select_rect=select_rect,
        is_talent_ascend=is_talent_ascend,
        info_rect=info_rect,
    )
    return card


def get_cards(img: MatLike, selected: bool = False, heroes: bool = False):
    # takes 2.9ms to execute, using cached data
    max_width = 100
    max_height = 100
    if selected:
        color = np.array([74, 64, 66])  # gray selected bg of card
    else:
        color = np.array([45, 31, 24])  # black bg of card
    if heroes:
        color = np.array([255, 223, 207])  # white bg when card is selected
        max_width = 125
        max_height = 125
    objs = get_objects(
        img,
        color,
        min_width=50,
        min_height=50,
        max_width=max_width,
        max_height=max_height,
        erode=5,
        dilate=25,
    )
    out: list[Card] = []
    for obj in objs:
        icon_rect, _ = obj
        details_size = 0.5 if not selected else 1.0 if heroes else 1.5
        card = get_card_by_icon_rect(img, icon_rect, details_size=details_size)
        out.append(card)
    return out


def draw_cards(img: MatLike, cards: list[Card]):
    draw = partial(draw_text_with_background, img, font_scale=0.8)
    for card in cards:
        x, y, w, h = card.rect
        color = (0, 255, 0) if card.is_level_up else (0, 0, 255)
        cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
        txt = card.unit_name[:10] if not card.is_locked else "locked"
        draw(txt, (x, y), color)
        if card.is_tick_mark:
            draw("selected", (x, y + 10), (0, 255, 0))

        if card.level_up_rect != (-1, -1, -1, -1):
            y = card.level_up_rect[1]
            draw("level_up", (x, y), (0, 255, 0))

        if card.select_rect != (-1, -1, -1, -1):
            y = card.select_rect[1]
            draw("select", (x, y), (0, 255, 0))

        if card.info_rect != (-1, -1, -1, -1):
            y = card.select_rect[1]
            draw("info", (x, y), (0, 255, 0))


def get_is_next_card_button(img: MatLike) -> bool:
    return bool(get_objects(img, WHITE, 5, roi=RECTANGLES["next_card"], min_area=50))


def get_card_count(img: MatLike, ocr: OCR):
    # get count of available cards for each units
    # ref [rr/assets/test_images/cards20.png]
    # removing last digit as it is required cards to level up
    # since card itself is counted as one, adding one to detected value
    try:
        img = crop(img, RECTANGLES["card_count"])
        threshed = cv2.inRange(img, CARD_COUNT, WHITE)
        value = int(ocr.card_count.get_word(threshed))
        return int(value / 10) + 1
    except DiffOCRError:
        return 0
    except ValueError:
        return 0


def get_is_perks_active(img: MatLike) -> bool:
    return bool(
        get_objects(
            img, color=STORE_TAB_ACTIVE_COLOR, roi=RECTANGLES["perks"], min_area=30
        )
    )
