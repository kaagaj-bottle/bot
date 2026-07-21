from cv2.typing import MatLike

from rr.constants import (
    COLLECT_BUTTON_COLOR,
    CRYSTAL_COLOR,
    EVENT_COIN_COLOR,
    FESTIVAL_PRESENT,
    GREEN_NOTIF_BADGE_COLOR,
    MORE_CHIPS_NOTIF,
    MORE_SPINS,
    PURPLE_NOTIF_BADGE_COLOR,
)
from rr.labels import RECTANGLES
from rr.vision.currencies import get_currency_by_rect
from rr.vision.ocr import OCR
from rr.vision.shortcuts import get_objects


def get_is_starry_reward(img: MatLike) -> bool:
    # takes 0.16ms to execute
    # ref: rr\assets\test_images\festival_of_talents0.png
    return bool(
        get_objects(
            img, FESTIVAL_PRESENT, roi=RECTANGLES["starry_reward"], min_area=250
        )
    )


def get_is_more_chips_notif(img: MatLike) -> bool:
    # takes 0.03ms to execute
    # ref: rr\assets\test_images\festival_of_talents4.png
    return bool(
        get_objects(
            img, MORE_CHIPS_NOTIF, roi=RECTANGLES["more_chips_notif"], min_area=60
        )
    )


def get_is_festive_spin_notif1(img: MatLike) -> bool:
    # takes 0.029ms to execute
    # ref: rr\assets\test_images\festival_of_talents3.png
    return bool(
        get_objects(
            img,
            GREEN_NOTIF_BADGE_COLOR,
            roi=RECTANGLES["festival_carousel_notif"],
            min_area=150,
            dilate=5,
        )
    )


def get_is_festive_spin_notif2(img: MatLike) -> bool:
    # we can spin with after watching ads
    # takes 0.029ms to execute
    # ref: rr\assets\test_images\festival_of_talents8.png
    return bool(
        get_objects(
            img,
            PURPLE_NOTIF_BADGE_COLOR,
            roi=RECTANGLES["festival_carousel_notif"],
            min_area=100,
            dilate=5,
        )
    )


def get_is_festive_collection_avail(img: MatLike) -> bool:
    # takes 0.025ms to execute
    return bool(
        get_objects(
            img, MORE_SPINS, roi=RECTANGLES["festive_card_collection"], min_area=150
        )
    )


def get_talent_coins(img: MatLike, ocr: OCR):
    return get_currency_by_rect(img, RECTANGLES["magic_dust"], ocr)


def get_is_festive_spin_avail(img: MatLike) -> bool:
    # takes 0.02ms to execute
    # ref: rr\assets\test_images\festival_of_talents4.png
    return bool(
        get_objects(
            img, COLLECT_BUTTON_COLOR, roi=RECTANGLES["festive_spin"], min_area=20
        )
    )


def get_is_crystal(img: MatLike):
    return bool(
        get_objects(img, CRYSTAL_COLOR, roi=RECTANGLES["card_value"], min_area=40)
    )


def get_is_festive_store(img: MatLike):
    # use blue color inside of talent coin to detect if it is festive store
    return bool(
        get_objects(img, EVENT_COIN_COLOR, roi=RECTANGLES["festive_store"], min_area=2)
    )
