from typing import Literal

import cv2
import numpy as np
from cv2.typing import MatLike

from rr.constants import ASSETS_DIR, PVE_MODIFIER_RECT_COLOR
from rr.labels import RECTANGLES
from rr.vision.hist import get_hist, get_hists_by_file
from rr.vision.utils import crop, in_range_loose


def get_is_modifier(
    img: MatLike,
    modifier_name: str,
    modifier_type: Literal["good"] | Literal["bad"] = "bad",
):
    path = ASSETS_DIR / "dungeon_modifiers" / f"{modifier_name}.png"
    hist1 = get_hists_by_file(path)[0]
    label = (
        RECTANGLES["modifier1"] if modifier_type == "good" else RECTANGLES["modifier2"]
    )
    cropped_img = crop(img, label)
    hist2 = get_hist(cropped_img)
    score = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CHISQR_ALT)
    return score < 1000


def get_is_modifiers_blocked(img: MatLike):
    """
    Returns if the modifiers is block by tutorial hand
    Check rr/assets/test_images/in_game12.png
    """
    img = crop(img, RECTANGLES["modifier2"])
    color = np.array([243, 239, 227])  # tutorial hand color
    img = cv2.inRange(img, color, color)
    score = cv2.countNonZero(img)
    return score > 100


def get_is_bad_luck(img: MatLike):
    return get_is_modifier(img, "DungeonModifier17")


def get_is_curse(img: MatLike):
    return get_is_modifier(img, "DungeonModifier19")


# check if the positive modifier selection screen is visible
# check : rr/assets/test_images/in_game21.png
def get_is_positive_modifier_select(img: MatLike):
    rect = crop(img, RECTANGLES["pve_modifier_rect"])
    threshed = in_range_loose(rect, PVE_MODIFIER_RECT_COLOR, threshold=2)
    value = cv2.countNonZero(threshed)
    return value > 50
