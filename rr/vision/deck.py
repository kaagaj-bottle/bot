import cv2
import numpy as np
from cv2.typing import MatLike

from rr.vision.cards import get_card_by_icon_rect
from rr.vision.shortcuts import get_objects, get_objects_in_threshed_img
from rr.vision.types import Card, Rect
from rr.vision.utils import crop


def get_deck_rect(img: MatLike):
    color = np.array([57, 74, 125])
    objs = get_objects(
        img,
        color,
        color_threshold=20,
        erode=3,
        dilate=7,
        min_height=150,
        min_width=400,
    )
    return objs


def get_deck(img: MatLike):
    rects = get_deck_rect(img)
    if not rects:
        cards: list[Card] = []
        return cards
    off_x, off_y, w, h = rects[0][0]
    deck_img = crop(img, (off_x, off_y, w, h))

    # find standard cards rectangles
    threshed_img = cv2.cvtColor(deck_img, cv2.COLOR_BGR2HSV)
    threshed_img = cv2.inRange(
        threshed_img, np.array([0, 0, 0]), np.array([255, 200, 60])
    )
    standard_cards = get_objects_in_threshed_img(
        threshed_img,
        min_height=40,
        min_width=50,
        min_aspect_ratio=0.9,
        max_aspect_ratio=1.5,
    )

    # find legendary cards rectangles
    threshed_img = cv2.inRange(
        deck_img, np.array([0, 140, 240]), np.array([30, 255, 255])
    )
    legendary_cards = get_objects_in_threshed_img(
        threshed_img,
        dilate=4,
        min_height=40,
        min_width=50,
        min_aspect_ratio=0.9,
        max_aspect_ratio=1.5,
    )

    objs = standard_cards + legendary_cards

    # important, fix the rectangle of detected card
    # sometimes, some portion of card is cropped
    # we use the the width of the card to predict
    # the height and y of the card
    card_rects: list[Rect] = []
    for r, _ in objs:
        x, y, w, h = r
        card_rects.append((x, y + h - w, w, w))

    cards = [
        get_card_by_icon_rect(img, (x + off_x, y + off_y, w, h), details_size=0.6)
        for (x, y, w, h) in card_rects
    ]
    cards.sort(key=lambda c: c.rect[0])
    return cards
