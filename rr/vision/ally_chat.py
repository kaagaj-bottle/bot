from typing import Optional

import cv2
from cv2.typing import MatLike

from rr.constants import ALLY_CHAT_COLOR, QUICKCHAT_BG
from rr.labels import RECTANGLES
from rr.models import AllyMessage
from rr.vision.utils import crop, in_range_loose


def get_ally_chat(img: MatLike) -> Optional[AllyMessage]:
    # returns AllyMessage.HELP or AllyMessage.THANKS based on color threshold
    # ref img: rr/assets/test_images/ally_chat2.png
    # takes 0.01ms to execute
    cropped = crop(img, RECTANGLES["ally_message"])
    threshed = in_range_loose(cropped, ALLY_CHAT_COLOR, threshold=5)
    count = cv2.countNonZero(threshed)
    if 150 < count <= 195:
        return AllyMessage.HELP
    elif 195 < count <= 230:
        return AllyMessage.THANKS
    return None


def get_is_quickchat_open(img: MatLike):
    # detects if quick-chat window is open
    # takes 0.006ms to execute
    cropped = crop(img, RECTANGLES["quick_chat_thanks"])
    threshed = in_range_loose(cropped, QUICKCHAT_BG, threshold=5)
    count = cv2.countNonZero(threshed)
    return count > 45
