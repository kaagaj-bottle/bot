import cv2
import numpy as np
from cv2.typing import MatLike

from rr.constants import MANA_COLOR
from rr.vision.ocr import OCR
from rr.vision.types import Mana, ManaButton
from rr.vision.utils import crop, draw_text_with_background, vh, vw


def get_mana_info(img: MatLike, ocr: OCR):
    # NOTE: takes 1ms to execute
    x, y, w, h = vw(img, 20), vh(img, 80), vw(img, 60), vh(img, 10)
    img = img[y : y + h, x : x + w]
    img_threshed = cv2.inRange(img, MANA_COLOR, MANA_COLOR)
    kernel = np.ones((10, 10), np.uint8)
    img_dilated = cv2.dilate(img_threshed, kernel)
    cnts, _ = cv2.findContours(img_dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    rects = [cv2.boundingRect(cnt) for cnt in cnts]
    rects = [r for r in rects if r[2] * r[3] > 50]  # area
    rects.sort(key=lambda r: r[0])  # sort by x
    if len(rects) != 2:
        return Mana(), ManaButton()  # invalid

    mana_rect = rects[0]
    mana_cost_rect = rects[1]

    x1, y1, w1, h1 = mana_rect
    mana_img = crop(img_threshed, (x1, y1, w1, h1))
    mana_value = int(ocr.digits_average.get_word(mana_img))
    mana = Mana(value=mana_value, rect=(x + x1, y + y1, w1, h1))

    x1, y1, w1, h1 = mana_cost_rect
    mana_cost_color = crop(img, (x1, y1, w1, h1))
    mana_cost_img = crop(img_threshed, (x1, y1, w1, h1))
    mana_cost_hsl = cv2.cvtColor(mana_cost_color, cv2.COLOR_BGR2HSV)
    mana_cost = int(ocr.digits_average.get_word(mana_cost_img))
    saturation = mana_cost_hsl[:, :, 1].mean()

    return mana, ManaButton(
        is_ready=saturation > 100,
        mana_cost=mana_cost,
        rect=(x + x1, y + y1, w1, h1),
    )


def draw_mana_info(img: MatLike, mana_info: tuple[Mana, ManaButton]):
    mana, mana_button = mana_info
    if mana.value != -1:
        x, y, w, h = mana.rect
        txt = "mana" + "=" + str(mana.value)
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        draw_text_with_background(img, txt, (x, y - 12))

    if mana_button.rect[0] != -1:
        x, y, w, h = mana_button.rect
        color = (0, 255, 0) if mana_button.is_ready else (0, 0, 255)
        mana_cost = str(mana_button.mana_cost)
        txt = "mana_btn" + "," + mana_cost
        cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
        draw_text_with_background(img, txt, (x, y - 12), color=color)
