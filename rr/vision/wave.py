import cv2
import numpy as np
from cv2.typing import MatLike

from rr.labels import RECTANGLES
from rr.vision.types import Rect, Wave
from rr.vision.utils import crop


def get_wave_rects(img: MatLike, roi: Rect):
    img = crop(img, roi)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    img = cv2.inRange(img, np.array([0, 0, 220]), np.array([255, 1, 255]))
    img = cv2.dilate(img, np.ones((3, 3)))
    cnts, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    rects: list[Rect] = []
    for c in cnts:
        area = cv2.contourArea(c)
        if area > 50:
            x, y, w, h = cv2.boundingRect(c)
            rects.append((x, y, w, h))
    return rects


def get_wave_vertical(img: MatLike):
    roi = RECTANGLES["pve_wave_vertical"]
    x, y, _, h = roi
    rects = get_wave_rects(img, roi)
    if rects == []:
        return Wave()
    rects.sort(key=lambda r: r[1])
    rect = rects[0]
    x1, y1, w1, h1 = rect
    value = y1
    return Wave(progress=(h - value) / h, rect=(x + x1, y + y1, w1, h1))


def get_wave_horizontal(img: MatLike):
    roi = RECTANGLES["pve_wave_horizontal"]
    x, y, w, _ = roi
    rects = get_wave_rects(img, roi)
    if rects == []:
        return Wave()
    rects.sort(key=lambda r: r[0] + r[1], reverse=True)
    rect = rects[0]
    x1, y1, w1, h1 = rect
    value = rect[0] + rect[1]
    return Wave(progress=value / w, rect=(x + x1, y + y1, w1, h1))


def get_wave(img: MatLike):
    wave = get_wave_horizontal(img)
    if wave.progress >= 0:
        wave.progress = 0.5 + wave.progress / 2
        return wave
    wave = get_wave_vertical(img)
    if wave.progress >= 0:
        wave.progress /= 2
        return wave
    return Wave()


def draw_wave(img: MatLike, wave: Wave):
    x, y, w, h = wave.rect
    if x >= 0:
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 2)
