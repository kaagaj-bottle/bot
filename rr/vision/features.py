from functools import lru_cache
from typing import Optional, Sequence, cast

import cv2
import numpy as np
from cv2.typing import MatLike
from numpy.typing import NDArray

from rr.vision.types import FeatureMatch

orb = cv2.ORB.create()


def detect_and_compute(img: MatLike):
    res = orb.detectAndCompute(img, None)  # type: ignore
    return cast(tuple[Sequence[cv2.KeyPoint], Optional[MatLike]], res)


@lru_cache
def detect_and_compute_by_file(path: str, resize: tuple[int, int] = (50, 50)):
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    img = cv2.resize(img, resize, interpolation=0)
    kp, des = detect_and_compute(img)
    return kp, des, img


def draw_features(matches: list[FeatureMatch]):
    out: list[NDArray[np.uint8]] = []
    for _, img1, kp1, img2, kp2, good in matches[:5]:
        img = cv2.drawMatches(img1, kp1, img2, kp2, good, None)  # type: ignore
        img = cast(NDArray[np.uint8], img)
        out.append(img)
    return out
