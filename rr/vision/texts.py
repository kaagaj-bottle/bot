from typing import List, Sequence, cast

import cv2
import numpy as np
import numpy.typing as npt
from cv2.typing import MatLike
from pytesseract_api import TessPageSegMode, image_to_string

from rr.constants import TESSDATA_PATH, TESSLIB_PATH, TEXT_COLORS
from rr.vision.types import Text
from rr.vision.utils import in_range_loose


def get_threshed_img(
    img: MatLike,
    colors: list[npt.NDArray[np.uint8]] = TEXT_COLORS,
) -> MatLike:
    # NOTE: performance warning, each color takes 1ms to process
    # O(n) complexity

    # Create individual masks for each color
    masks = [cv2.inRange(img, color, color) for color in colors]

    # Combine masks using logical OR operation
    combined_mask: MatLike = masks[0]
    for mask in masks[1:]:
        combined_mask: MatLike = cv2.bitwise_or(combined_mask, mask)
    return combined_mask


def get_is_valid_letter(cnt: MatLike) -> bool:
    _, _, w, h = cv2.boundingRect(cnt)
    is_line = h == 1 and w >= 5
    # one word can not have width greater than 50
    valid_w = w < 50
    # one letter can't be too big
    valid_area = w * h < 900  # 30x30
    return not is_line and valid_w and valid_area


def get_is_valid_line(cnt: MatLike) -> bool:
    is_area = cv2.contourArea(cnt) >= 500
    _, _, w, h = cv2.boundingRect(cnt)
    is_dimensions = w >= 28 and 17 < h <= 100 and w >= h
    return is_area and is_dimensions


def remove_bad_cnts_pre_dilation(img: MatLike) -> None:
    # NOTE: takes around 1ms to process
    # removes contours that does not contain text before dilation
    cnts, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    bad_cnts = [c for c in cnts if not get_is_valid_letter(c)]
    # draw the bad contours on the original image
    cv2.drawContours(img, bad_cnts, -1, [0], -1)


def remove_bad_cnts_post_dilation(
    cnts: Sequence[MatLike], img: MatLike
) -> tuple[List[MatLike], MatLike]:
    # NOTE: takes around 1ms to process
    # removes invalid lines from image and
    data = [(c, get_is_valid_line(c)) for c in cnts]
    bad_cnts = [c for c, valid in data if not valid]
    good_cnts = [c for c, valid in data if valid]
    # draw the bad contours on the original image
    cv2.drawContours(img, bad_cnts, -1, [0], -1)
    return good_cnts, img


def get_text_by_rect(img: MatLike, rect: tuple[int, int, int, int]) -> Text:
    x, y, w, h = rect
    img = img[y : y + h, x : x + w]
    value = image_to_string(
        img,
        psm=TessPageSegMode.PSM_SINGLE_BLOCK,
        tessdata_path=str(TESSDATA_PATH),
        lib_path=str(TESSLIB_PATH),
    )
    return Text(value=value, rect=rect)


def get_texts_in_screen(
    img: MatLike,
    colors: list[npt.NDArray[np.uint8]] = TEXT_COLORS,
    pre_dilation_filters: bool = True,
    post_dilation_filters: bool = True,
) -> tuple[list[Text], MatLike]:
    threshed_img = get_threshed_img(img, colors)
    if pre_dilation_filters:
        remove_bad_cnts_pre_dilation(threshed_img)
    dilated_img = cv2.dilate(threshed_img, np.ones((10, 10), np.uint8))
    cnts, _ = cv2.findContours(dilated_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if post_dilation_filters:
        cnts, threshed_img = remove_bad_cnts_post_dilation(cnts, threshed_img)
    rects = [cv2.boundingRect(c) for c in cnts]
    rects = [cast(tuple[int, int, int, int], r) for r in rects]
    texts = [get_text_by_rect(threshed_img, r) for r in rects]
    return texts, threshed_img  # debug image


def draw_texts(img: MatLike, texts: list[Text], draw_empty: bool = True):
    for text in texts:
        if not draw_empty and not text.value:
            continue
        x, y, w, h = text.rect
        txt = text.value.replace("\n", " ")
        txt_size, _ = cv2.getTextSize(txt, 1, 1, 1)
        t_w, t_h = txt_size
        t_x, t_y = x, y - 5
        b_x, b_y = t_x, t_y - t_h
        cv2.rectangle(img, (b_x, b_y), (b_x + t_w, b_y + t_h), (0, 0, 0), -1)
        cv2.putText(img, txt, (t_x, t_y), 1, 1, (0, 255, 0), 1)
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 1)


def get_text_has_color(
    img: MatLike, text: Text, color: npt.NDArray[np.uint8], threshold: int = 0
) -> bool:
    """Checks if a text image has certain color in it"""
    x, y, w, h = text.rect
    img = img[y : y + h, x : x + w]
    mask = in_range_loose(img, color, threshold=threshold)
    return bool(np.any(mask))
