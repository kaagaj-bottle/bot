import cv2
from cv2.typing import MatLike

from rr.constants import CONT_LEGAL_TERMS
from rr.labels import RECTANGLES
from rr.vision.utils import crop, draw_text_with_background, in_range_loose


def get_is_legalinfo_screen(img: MatLike):
    # detects if legal applicable rules accept screen is visible
    # takes 0.006ms to execute
    cropped = crop(img, RECTANGLES["continue_legal_terms"])
    threshed = in_range_loose(cropped, CONT_LEGAL_TERMS, threshold=2)
    return cv2.countNonZero(threshed) > 70


def draw_legalinfo_screen(img: MatLike, is_legalinfo_screen: bool):
    x, y, w, h = RECTANGLES["continue_legal_terms"]
    color = (0, 255, 0) if is_legalinfo_screen else (0, 0, 255)
    cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
    draw_text_with_background(
        img, f"legal_info={is_legalinfo_screen}", (x, y - 12), color
    )
