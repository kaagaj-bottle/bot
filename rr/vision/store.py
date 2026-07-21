from functools import partial

import cv2
import numpy as np
from cv2.typing import MatLike

from rr.constants import (
    COLLECT_BUTTON_COLOR,
    CRYSTAL_COLOR,
    GOLD_COLOR,
    LEVEL_UP_COLOR,
    LEVEL_UP_COLOR_2,
    STORE_BLACKSMITH_GIFT_COLOR,
    STORE_CARD_ACTIVE_COLOR,
    STORE_CARD_BLACKSMITH_INACTIVE,
    STORE_CARD_GIFT_COLOR,
    STORE_CARD_INACTIVE_COLOR,
    STORE_TAB_ACTIVE_COLOR,
    WHITE,
)
from rr.labels import RECTANGLES
from rr.vision.cards import get_card_unit_by_hist
from rr.vision.ocr import OCR
from rr.vision.types import Rect, StoreCard
from rr.vision.utils import crop, draw_text_with_background, in_range_loose


def get_is_store_primary_active(img: MatLike):
    cropped_img = crop(img, RECTANGLES["store_primary"])
    threshed_img = in_range_loose(cropped_img, STORE_TAB_ACTIVE_COLOR)
    value = cv2.countNonZero(threshed_img)
    return value > 100


def get_is_store_sales_active(img: MatLike):
    cropped_img = crop(img, RECTANGLES["store_sales"])
    threshed_img = in_range_loose(cropped_img, STORE_TAB_ACTIVE_COLOR)
    value = cv2.countNonZero(threshed_img)
    return value > 100


def get_is_store_workshop_active(img: MatLike):
    cropped_img = crop(img, RECTANGLES["store_workshop"])
    threshed_img = in_range_loose(cropped_img, STORE_TAB_ACTIVE_COLOR)
    value = cv2.countNonZero(threshed_img)
    return value > 100


def get_is_magic_dust_exchange(img: MatLike):
    cropped_img = crop(img, RECTANGLES["magic_dust_exchange"])
    threshed_img = in_range_loose(cropped_img, COLLECT_BUTTON_COLOR)
    value = cv2.countNonZero(threshed_img)
    return value > 100


def get_card_currency(img: MatLike):
    threshed_img = in_range_loose(img, GOLD_COLOR)
    score = cv2.countNonZero(threshed_img)
    if score > 25:
        return "gold"
    threshed_img = in_range_loose(img, CRYSTAL_COLOR)
    score = cv2.countNonZero(threshed_img)
    if score > 25:
        return "crystal"
    return "null"


def get_is_store_card_unit(img: MatLike, rect: Rect):
    """Returns whether the card in shop is unit or not if unit then it also returns unit name"""
    x, y, _, _ = rect
    _, _, level_up_w, level_up_h = RECTANGLES["store_unit_level_up"]
    level_up_x_off = 25
    level_up_y_off = 125
    level_up_img = crop(
        img,
        (x + level_up_x_off, y + level_up_y_off, level_up_w, level_up_h),
    )
    thresh_1 = in_range_loose(level_up_img, LEVEL_UP_COLOR, 5)  # blue color
    count = np.sum(np.nonzero(thresh_1))
    thresh_2 = in_range_loose(level_up_img, LEVEL_UP_COLOR_2, 5)  # green color
    count_2 = np.sum(np.nonzero(thresh_2))

    unit = count != 0 or count_2 != 0
    if unit:
        _, _, unit_w, unit_h = RECTANGLES["store_unit"]
        store_unit_x_off = 35
        store_unit_y_off = 60
        store_unit_img = crop(
            img, (x + store_unit_x_off, y + store_unit_y_off, unit_w, unit_h)
        )
        unit_name, _, _ = get_card_unit_by_hist(store_unit_img)
        return True, unit_name
    return False, "Unknown"


def get_store_cards_by_color(
    img: MatLike, color: MatLike, ocr: OCR, parse_value: bool = True
):
    threshed_img = in_range_loose(img, color)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (100, 3))
    threshed_img = cv2.erode(threshed_img, kernel)
    cnts, _ = cv2.findContours(threshed_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cards: list[StoreCard] = []
    _, _, card_w, card_h = RECTANGLES["store_card"]
    _, _, _, value_h = RECTANGLES["store_card_value"]
    _, img_w = img.shape[:2]
    for c in cnts:
        x, y, w, _ = cv2.boundingRect(c)
        x = int(x + w / 2 - card_w / 2)
        y = y - card_h
        h = card_h
        if y < 0:
            h = h + y
            y = 0
        if h < 100:
            continue
        if x < 0 or x + card_w > img_w:
            continue
        rect = (x, y, card_w, h)
        value_img = crop(img, (x, y + h - value_h, card_w, value_h))
        if parse_value:
            threshed_img = cv2.inRange(value_img, WHITE, WHITE)
            value = ocr.digits_block.get_word(threshed_img)
            value = int(value) if value.isdigit() else -1
        else:
            value = -1
        currency = get_card_currency(value_img)
        is_unit, unit_name = get_is_store_card_unit(img, rect)
        cards.append(
            StoreCard(
                rect=rect,
                value=value,
                currency=currency,
                is_unit=is_unit,
                unit_name=unit_name,
            )
        )
    return cards


def get_store_cards(img: MatLike, ocr: OCR):
    cards = partial(get_store_cards_by_color, img, ocr=ocr)
    active_cards = cards(STORE_CARD_ACTIVE_COLOR)
    inactive_cards = cards(STORE_CARD_INACTIVE_COLOR, parse_value=False)
    gift_cards = cards(STORE_CARD_GIFT_COLOR, parse_value=False)
    blacksmith_gift = cards(STORE_BLACKSMITH_GIFT_COLOR, parse_value=False)
    blacksmith_inactive = cards(STORE_CARD_BLACKSMITH_INACTIVE, parse_value=False)
    for c in active_cards:
        c.is_active = True
    for c in gift_cards + blacksmith_gift:
        c.is_active = True
        c.is_gift = True
    return (
        active_cards
        + inactive_cards
        + gift_cards
        + blacksmith_inactive
        + blacksmith_gift
    )


def draw_store_cards(img: MatLike, cards: list[StoreCard]):
    for c in cards:
        x, y, w, h = c.rect
        color = (0, 255, 0) if c.is_active else (0, 0, 255)
        cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
        x += 1
        y += 1
        draw = partial(draw_text_with_background, img, font_scale=0.8, color=color)
        draw(f"value={c.value}", (x, y))
        draw(f"currency={c.currency}", (x, y + 10))
        draw(f"gift={c.is_gift}", (x, y + 20))
        draw(f"unit={c.is_unit}", (x, y + 30))
        draw(f"name={c.unit_name}", (x, y + 40))
