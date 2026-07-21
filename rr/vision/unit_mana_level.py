from functools import partial
from glob import glob
from pathlib import Path
from typing import cast

import cv2
import numpy as np
from cachetools import LRUCache
from cv2.typing import MatLike

from rr.constants import ASSETS_DIR, MANA_COLOR
from rr.vision.features import detect_and_compute, detect_and_compute_by_file
from rr.vision.ocr import OCR
from rr.vision.types import FeatureMatch, UnitManaLevel
from rr.vision.units import get_all_unit_names
from rr.vision.utils import (
    crop_borders,
    draw_text_with_background,
    in_range_loose,
    vh,
    vw,
)

unit_cache = LRUCache[int, str](maxsize=5)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)


def get_is_ready(img: MatLike) -> bool:
    w = img.shape[1]
    img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # crop borders only take middle portion of image for better accuracy
    # see docs/unit-mana-level-vision-module.png
    img = crop_borders(img, w // 3)
    w, h, _ = img.shape

    # This check is to prevent RuntimeWarning: Mean of empty slice
    if w * h <= 0:
        return False
    saturation = img[:, :, 1].mean()
    return saturation > 30


def get_unit_by_feature(img: MatLike, path: str, resize: tuple[int, int] = (50, 50)):
    # first time to execute is high
    # it drastically reduces after descriptors is cached
    # takes 50 to 300ms to execute
    units = str(get_all_unit_names())
    img = cv2.resize(img, resize, interpolation=0)
    data = []
    for p in glob(path):
        name = Path(p).stem
        if name not in units:
            continue
        kp, des = detect_and_compute(img)
        kp1, des1, img1 = detect_and_compute_by_file(p, resize=resize)
        if des is None or des1 is None:
            continue
        matches = bf.match(des, des1)
        good = [m for m in matches if m.distance < 40]
        out = (name, img, kp, img1, kp1, good)
        data.append(out)
    data = cast(list[FeatureMatch], data)
    data.sort(key=lambda x: len(x[5]), reverse=True)
    return data[:5]


def get_unit_mana_level(img: MatLike, ocr: OCR) -> list[UnitManaLevel]:
    # This algorithm is very fast, 0.5ms to execute
    # but OCR is the bottleneck, 1.8ms to execute
    off_x = 0
    off_y = vh(img, 85)
    h = vh(img, 15)  # 15% screen height, bottom
    w = vw(img, 100)
    img = img[off_y : off_y + h, off_x : off_x + w]
    threshed = cv2.inRange(img, np.array([30, 30, 50]), np.array([45, 50, 80]))
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 20))
    threshed = cv2.erode(threshed, kernel)
    threshed = cv2.dilate(threshed, kernel)
    cnts, _ = cv2.findContours(threshed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if cnts == ():
        return []
    rects = [cv2.boundingRect(cnt) for cnt in cnts]
    # width and height
    rects = [r for r in rects if r[2] < 10 and r[3] > 25]
    rects.sort(key=lambda x: x[0])
    if rects == []:
        return []
    y = min(rects, key=lambda x: x[1])[1]
    h = max(rects, key=lambda x: x[3])[3]
    rect_pairs = list(zip(rects, rects[1:]))
    output: list[UnitManaLevel] = []
    count = int(len(rects) / 2)
    for i in range(0, len(rect_pairs), 2):
        x = rect_pairs[i][0][0]
        x1 = rect_pairs[i][1][0]
        w = x1 - x
        icon_img: MatLike = img[y : y + h, x : x + w]
        try:
            mana_cost_img = img[int(y + h * 0.8) :, x : x + w]
            mana_cost_img = in_range_loose(mana_cost_img, MANA_COLOR, 5)
            mana_cost = int(ocr.digits_average.get_word(mana_cost_img))
        except ValueError:
            mana_cost = -1

        if mana_cost == 100:
            level = 1
        elif mana_cost == 200:
            level = 2
        elif mana_cost == 400:
            level = 3
        elif mana_cost == 700:
            level = 4
        else:
            level = 5  # mana cost is -1

        try:
            # NOTE: it takes 1000ms to execute this first time
            # it takes 450ms to excute if not cached
            # it takes 0ms to execute if cached
            unit_name = unit_cache.get(i)
            if unit_name is None:
                icon_img_gray = cv2.cvtColor(icon_img, cv2.COLOR_BGR2GRAY)
                icon_img_gray = crop_borders(icon_img_gray, 4)
                matches = get_unit_by_feature(
                    icon_img_gray,
                    str(ASSETS_DIR / "units50x50" / "*.png"),
                    resize=(250, 250),
                )
                unit_name = matches[0][0]
                # do not cache when unit count is not 5 to avoid
                # the bug where units were detected incorrectly
                if count == 5:
                    unit_cache[i] = unit_name
        except IndexError:
            unit_name = "unknown"

        output.append(
            UnitManaLevel(
                unit_name=unit_name,
                is_ready=get_is_ready(icon_img),
                rect=(x + off_x, y + off_y, w, h),
                mana_cost=mana_cost,
                level=level,
            )
        )
    return output


def draw_unit_mana_level(img: MatLike, mana_levels: list[UnitManaLevel]):
    draw_text = partial(draw_text_with_background, img, font_scale=0.8)
    for mana_level in mana_levels:
        x, y, w, h = mana_level.rect
        color = (0, 255, 0) if mana_level.is_ready else (0, 0, 255)
        unit_name = mana_level.unit_name
        cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
        draw_text(unit_name[:6], (x, y), color=color)
        draw_text("lvl" + str(mana_level.level), (x, y + 10), color=color)
        draw_text(str(mana_level.mana_cost), (x, y + 20), color=color)
