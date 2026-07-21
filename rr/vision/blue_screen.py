import cv2
from cv2.typing import MatLike

from rr.constants import BLUE_SCREEN_COLOR_LOW, BLUE_SCREEN_COLOR_UPP


def get_is_blue_screen(img: MatLike):
    last_row: MatLike = img[-1:]
    threshed_img = cv2.inRange(last_row, BLUE_SCREEN_COLOR_LOW, BLUE_SCREEN_COLOR_UPP)
    match = cv2.countNonZero(threshed_img)
    score = match / img.shape[1]
    return score > 0.5
