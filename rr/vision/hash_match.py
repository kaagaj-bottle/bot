from functools import lru_cache
from typing import cast

import cv2
import numpy as np
import numpy.typing as npt
from cv2.typing import MatLike

from rr.vision.templates import get_template

AVG_HASH = cv2.img_hash.AverageHash().create()


@lru_cache
def get_hash_by_tmpl_name(tmpl_name: str) -> npt.NDArray[np.uint8]:
    img = get_template(tmpl_name, cv2.IMREAD_GRAYSCALE)
    return compute_hash(img)


def get_hamming_dist_display(dist: float) -> str:
    return f"{int((1 - dist / 64) * 100)}%"


def get_hamming_distance(
    hsh1: npt.NDArray[np.uint8], hsh2: npt.NDArray[np.uint8]
) -> int:
    hsh1_bits = np.unpackbits(hsh1)
    hsh2_bits = np.unpackbits(hsh2)
    dist = np.bitwise_xor(hsh1_bits, hsh2_bits)
    dist = np.count_nonzero(dist)
    return int(dist)


def compute_hash(img: MatLike) -> npt.NDArray[np.uint8]:
    hsh = AVG_HASH.compute(img)
    hsh = cast(npt.NDArray[np.uint8], hsh)
    return hsh


def match_hash(img: MatLike, hsh: npt.NDArray[np.uint8], threshold: int = 5) -> bool:
    hsh1 = compute_hash(img)
    dist = get_hamming_distance(hsh, hsh1)
    return dist < threshold
