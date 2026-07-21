from typing import List, Literal, Optional

import cv2
import numpy as np
from cv2.typing import MatLike

from rr.vision.hash_match import (
    compute_hash,
    get_hamming_dist_display,
    get_hamming_distance,
    get_hash_by_tmpl_name,
)
from rr.vision.types import Rect
from rr.vision.utils import crop, draw_text_with_background, in_range_loose


def get_hamming_dist_by_rect(img: MatLike, rect: Rect, templ_name: str) -> int:
    x, y, w, h = rect
    cropped_img: MatLike = img[y : y + h, x : x + w]
    hsh = get_hash_by_tmpl_name(templ_name)
    hsh1 = compute_hash(cropped_img)
    return get_hamming_distance(hsh, hsh1)


def get_objects_in_threshed_img(
    threshed_img: MatLike,
    templates: Optional[list[str]] = None,
    hash_threshold: int = 5,
    min_area: int = 100,
    min_height: Optional[int] = None,
    max_height: Optional[int] = None,
    min_width: Optional[int] = None,
    max_width: Optional[int] = None,
    erode: int = 0,
    dilate: int = 0,
    roi: Optional[Rect] = None,
    min_aspect_ratio: float = -1,
    max_aspect_ratio: float = -1,
) -> List[tuple[Rect, float]]:
    """
    This is a shortcut function for detecting objects in screen
    It uses thresholded image as input unlike get_objects()
    """
    # NOTE: takes 1.8ms to threshold and find contours
    # this value can increased by multiple times if there are
    # a lot of contours

    off_x = off_y = 0
    if roi:
        off_x, off_y, _, _ = roi
        threshed_img = crop(threshed_img, roi)
    if erode > 0:
        kernel = np.ones((erode, erode), np.uint8)
        threshed_img = cv2.erode(threshed_img, kernel)
    if dilate > 0:
        kernel = np.ones((dilate, dilate), np.uint8)
        threshed_img = cv2.dilate(threshed_img, kernel)
    cnts, _ = cv2.findContours(threshed_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    output: List[tuple[Rect, float]] = []
    for cnt in cnts:
        rect = cv2.boundingRect(cnt)
        x, y, w, h = rect
        obj_rect = (x + off_x, y + off_y, w, h)
        if min_area > 0:
            area = cv2.contourArea(cnt)
            if area < min_area:
                continue
        if min_height is not None and h < min_height:
            continue
        if max_height is not None and h > max_height:
            continue
        if min_width is not None and w < min_width:
            continue
        if max_width is not None and w > max_width:
            continue
        if min_aspect_ratio > 0 or max_aspect_ratio > 0:
            aspect_ratio = w / h
            if min_aspect_ratio > 0 and aspect_ratio < min_aspect_ratio:
                continue
            if max_aspect_ratio > 0 and aspect_ratio > max_aspect_ratio:
                continue
        if templates is None:
            output.append((obj_rect, 0))
            continue
        for tempalte in templates:
            hamming_dist = get_hamming_dist_by_rect(
                threshed_img, (x, y, w, h), tempalte
            )
            if hamming_dist < hash_threshold:
                output.append((obj_rect, hamming_dist))
    return output


def get_objects(
    img: MatLike,
    color: MatLike,
    color_threshold: int = 10,
    templates: Optional[list[str]] = None,
    hash_threshold: int = 5,
    min_area: int = 100,
    min_height: Optional[int] = None,
    max_height: Optional[int] = None,
    min_width: Optional[int] = None,
    max_width: Optional[int] = None,
    erode: int = 0,
    dilate: int = 0,
    roi: Optional[Rect] = None,
    min_aspect_ratio: float = -1,
    max_aspect_ratio: float = -1,
) -> List[tuple[Rect, float]]:
    """
    This is a shortcut function for detecting objects in screen
    It thresholds the image then finds the rectangles where the hash matches
    """
    # NOTE: takes 1.8ms to threshold and find contours
    # this value can increased by multiple times if there are
    # a lot of contours

    off_x = off_y = 0
    if roi:
        off_x, off_y, _, _ = roi
        img = crop(img, roi)

    threshed_img = in_range_loose(img, color, color_threshold)
    objs = get_objects_in_threshed_img(
        threshed_img,
        templates=templates,
        hash_threshold=hash_threshold,
        min_area=min_area,
        min_height=min_height,
        max_height=max_height,
        min_width=min_width,
        max_width=max_width,
        erode=erode,
        dilate=dilate,
        min_aspect_ratio=min_aspect_ratio,
        max_aspect_ratio=max_aspect_ratio,
    )
    objs = [((x + off_x, y + off_y, w, h), score) for (x, y, w, h), score in objs]
    return objs


def draw_objects(
    img: MatLike,
    objs: List[tuple[Rect, float]],
    label: str = "obj",
    draw_text: bool = True,
    draw_score: bool = True,
    draw_rect: bool = False,
    score_display: Literal["hamming_dist", "normed_dist"] = "hamming_dist",
    offset: tuple[int, int] = (0, 0),
) -> MatLike:
    off_x, off_y = offset
    for obj in objs:
        rect, score = obj
        x, y, w, h = rect
        x += off_x
        y += off_y
        txt = label
        if draw_rect:
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        if draw_text:
            if draw_score:
                if score_display == "hamming_dist":
                    score = get_hamming_dist_display(score)
                elif score_display == "normed_dist":
                    score = f"{int((1 - score) * 100)}%"
                txt += "," + str(score)
            draw_text_with_background(img, txt, (x, y))
    return img
