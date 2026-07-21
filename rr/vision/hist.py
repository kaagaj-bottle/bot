import os
from functools import lru_cache
from glob import glob
from pathlib import Path
from typing import cast

import cv2
from cv2.typing import MatLike

from rr.constants import ASSETS_DIR
from rr.labels import RECTANGLES
from rr.vision.exceptions import TemplateNotFound
from rr.vision.utils import crop, crop_borders


def get_hist(img: MatLike):
    img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # bins
    h_bins = 50  # hue bins
    s_bins = 60  # saturation bins
    hist_size = [h_bins, s_bins]
    # ranges
    h_ranges = [0, 180]  # hue varies from 0 to 179
    s_ranges = [0, 256]  # saturation from 0 to 255
    ranges = h_ranges + s_ranges
    # channels, use H and S
    channels = [0, 1]
    # calculate histogram
    hist = cv2.calcHist([img], channels, None, hist_size, ranges)
    return hist


@lru_cache()
def get_hists_by_file(path: str | Path, crop_border: int = 0) -> list[MatLike]:
    paths = glob(str(path))
    if not paths:
        raise TemplateNotFound(f'Templates are missing: "{path}"')
    out: list[MatLike] = []
    for file_path in paths:
        img = cv2.imread(file_path)
        if crop_border:
            img = crop_borders(img, crop_border)
        out.append(get_hist(img))
    return out


@lru_cache()
def get_hist_by_dir(
    dir_name: str | Path, crop_border: int = 0
) -> list[tuple[str, MatLike]]:
    pattern = os.path.join(dir_name, "*.png")
    out = []
    for file_path in glob(pattern):
        name = Path(file_path).stem
        img = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)
        if crop_border:
            img = crop_borders(img, crop_border)
        hsh = get_hist(img)
        data = (name, hsh)
        out.append(data)
    return cast(list[tuple[str, MatLike]], out)


@lru_cache()
def get_crystal_hist() -> MatLike:
    # crystalmancer purple crystal hist
    img = cv2.imread(str(ASSETS_DIR / "units" / "crystalmancer" / "base1.png"))
    roi = RECTANGLES["crystalmancer_crystal"]
    img = crop(img, roi)
    return get_hist(img)
