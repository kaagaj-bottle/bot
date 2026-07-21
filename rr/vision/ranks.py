from functools import lru_cache
from glob import glob
from pathlib import Path
from typing import List, cast

import cv2
import numpy as np
import numpy.typing as npt
from cv2.typing import MatLike

from rr.constants import ASSETS_DIR, GREY_RANK_OUTLINE
from rr.vision.exceptions import TemplateNotFound
from rr.vision.utils import get_common_pixel_count


@lru_cache
def get_rank_border_color(path: str | Path) -> npt.NDArray[np.uint8]:
    # NOTE: all unit template must have rank 1 image

    # takes 5.5ms for 120x120 image, but only called once
    # per unit type so it's fine
    img = cv2.imread(str(path))
    size = img.shape[:2]
    masks = get_rank_border_masks()
    for mask in masks:
        if mask.shape[:2] != size:
            continue
        masked_img = cv2.bitwise_and(img, img, mask=mask)
        non_black_pixels = np.any(masked_img != [0, 0, 0], axis=-1)
        flat_img = cast(npt.NDArray[np.uint8], img[non_black_pixels])
        colors, count = np.unique(flat_img, axis=0, return_counts=True)
        return colors[count.argmax()]
    raise TemplateNotFound(f"No valid mask found for {path}.")


@lru_cache
def get_rank_border_masks() -> List[MatLike]:
    masks: List[MatLike] = []
    for f in sorted(glob(str(ASSETS_DIR / "unit_masks" / "mask*.png"))):
        mask = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        _, mask = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
        masks.append(mask)
    return masks


@lru_cache
def get_rank_masks() -> tuple[List[MatLike], List[int]]:
    # returns a list of mask images for each rank sorted by value
    # hash[0] -> rank 1
    ranks: List[MatLike] = []
    max_values: List[int] = []
    for f in sorted(glob(str(ASSETS_DIR / "ranks60x60" / "*.png"))):
        mask = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        _, mask = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
        max_value = cv2.countNonZero(mask)
        ranks.append(mask)
        max_values.append(max_value)
    return ranks, max_values


def get_rank(
    img: MatLike, border_color: MatLike, fallback: bool = False
) -> tuple[int, float]:
    img1 = img
    lowerb = border_color.astype(np.int16) - 10
    upperb = border_color.astype(np.int16) + 10
    border_img = cv2.inRange(img, lowerb, upperb)
    rank_masks, max_values = get_rank_masks()
    border_img = cv2.resize(border_img, rank_masks[0].shape, interpolation=0)
    rank_scores = [get_common_pixel_count(border_img, mask) for mask in rank_masks]
    max_score = max(rank_scores)
    idx = rank_scores.index(max_score)
    confidence = max_score / max_values[idx]
    if confidence < 0.1 and not fallback:
        # ref [rr\assets\test_images\test.png]
        return get_rank(img1, GREY_RANK_OUTLINE, True)
    if confidence < 0.1:
        return -1, confidence
    return int(idx + 1), confidence
