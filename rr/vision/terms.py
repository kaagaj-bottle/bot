import cv2
from cv2.typing import MatLike

from rr.constants import TERMS_ACCEPT_COLOR
from rr.labels import RECTANGLES
from rr.vision.utils import crop, in_range_loose


def get_terms_accept(img: MatLike):
    # takes 0.152ms to execute
    rect = RECTANGLES["terms_accept_all"]
    cropped = crop(img, rect)
    threshed = in_range_loose(cropped, TERMS_ACCEPT_COLOR, threshold=5)
    cnts = cv2.findContours(threshed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    for cnt in cnts:
        x, y, w, h = cv2.boundingRect(cnt)

        if 246 <= w <= 250 and 16 <= h <= 20:
            return (x + rect[0], y + rect[1], w, h)
