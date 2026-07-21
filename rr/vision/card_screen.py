import cv2
from cv2.typing import MatLike

from rr.constants import GREEN_NOTIF_BADGE_COLOR, SUMMONING_COLOR, YELLOW_4
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects
from rr.vision.utils import crop, in_range_loose


def get_is_division_reward(img: MatLike):
    # takes 0.01ms to execute
    # check the green dot, top right side of division button
    # if green there is reward available
    cropped_img = crop(img, RECTANGLES["division_notification_badge"])
    notification = in_range_loose(cropped_img, GREEN_NOTIF_BADGE_COLOR, 10)
    count = cv2.countNonZero(notification)
    return count > 100


def get_is_talent_ascend_complete(img: MatLike) -> bool:
    # takes 0.05ms to execute
    # background of talent ascend screen is yellow
    # ref: rr\assets\test_images\cards11.png
    return bool(
        get_objects(img, YELLOW_4, roi=RECTANGLES["talent_ascended"], min_area=400)
    )


def get_legendary_summ(img: MatLike) -> bool:
    # takes 0.05ms to execute
    # detects dark background of cards available for summoning
    # ref: rr\assets\test_images\cards18.png
    return bool(
        get_objects(
            img, SUMMONING_COLOR, 5, roi=RECTANGLES["legendary_summoning"], min_area=100
        )
    )
