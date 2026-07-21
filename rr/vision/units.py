import re
from functools import lru_cache, partial
from pathlib import Path
from typing import List

import cv2
from cv2.typing import MatLike

from rr.constants import (
    ASSETS_DIR,
    BLOCKED_TILES,
    CURSED_TILE_COLOR_LOW,
    CURSED_TILE_COLOR_UPP,
)
from rr.labels import RECTANGLES
from rr.vision.exceptions import TemplateNotFound
from rr.vision.hist import get_crystal_hist, get_hist, get_hists_by_file
from rr.vision.ranks import get_rank, get_rank_border_color
from rr.vision.types import Unit
from rr.vision.utils import crop, crop_borders, draw_text_with_background

HISTCMP_METHOD = cv2.HISTCMP_BHATTACHARYYA

UNIT_START_X, UNIT_START_Y = 92, 472  # top left corner of units
UNIT_W = UNIT_H = 60


@lru_cache
def get_all_unit_names() -> List[str]:
    names = [p.stem for p in (ASSETS_DIR / "units").glob("*")]
    return names


def get_score_by_path(hist: MatLike, path: Path):
    return cv2.compareHist(
        hist, get_hists_by_file(path, UNIT_W // 4)[0], HISTCMP_METHOD
    )


def get_score_by_unit_name(hist: MatLike, compare_with: str):
    """
    :return: matched file path, score
    """
    path = (ASSETS_DIR / "units" / compare_with).glob("*.png")
    scores = [(p, get_score_by_path(hist, p)) for p in path]
    if scores == []:
        raise TemplateNotFound(ASSETS_DIR / "units" / compare_with)
    score = min(scores, key=lambda i: i[1])
    return score[0], 1 - score[1]


def get_is_cursed(img: MatLike):
    roi = [RECTANGLES["cursed_top_right"], RECTANGLES["cursed_bot_left"]]
    scores: list[float] = []
    for r in roi:
        cropped_img = crop(img, r)
        threshed_img = cv2.inRange(
            cropped_img, CURSED_TILE_COLOR_LOW, CURSED_TILE_COLOR_UPP
        )
        total = cropped_img.shape[0] * cropped_img.shape[1]
        score = cv2.countNonZero(threshed_img) / total
        scores.append(score)
    scores.sort(reverse=True)
    best = scores[0]
    return best >= 0.5, best


def get_unit(img: MatLike, choices: List[str], check_curse: bool = False) -> Unit:
    # https://docs.opencv.org/3.4/d8/dc8/tutorial_histogram_comparison.html
    # takes 0.1ms to detect an unit which is very fast
    # around 1.5 ms to detect all 15 units
    # this is excluding rank calculation

    # handle invalid choices
    if choices == []:
        return Unit()
    choices = choices + BLOCKED_TILES
    # check cursed, very fast algorithm, takes 0.05ms
    if check_curse:
        cursed, score = get_is_cursed(img)
    else:
        cursed, score = False, 1.0

    # crop the image from all sides to remove background
    # for more accurate histogram matching
    inner_img = crop_borders(img, UNIT_W // 4)
    hist = get_hist(inner_img)
    data = [get_score_by_unit_name(hist, u) for u in choices]
    data = [
        Unit(
            # name of the directory
            value=u[0].parent.stem,
            # matched file path
            file_path=str(u[0]),
            # name of the file, remove digits
            variant=re.sub(r"[0-9]+", "", u[0].stem),
            score=u[1],
            cursed=cursed,
            cursed_score=score,
        )
        for u in data
    ]
    data.sort(key=lambda u: u.score, reverse=True)
    best = data[0]
    if best.value in BLOCKED_TILES:
        best.is_blocked = True
        return best

    if best.score <= 0.20:
        best.value = "empty"
        return best

    # takes 0.07ms to detect an unit rank
    # around 1.05 ms to detect all 15 units
    border = get_rank_border_color(best.file_path)
    rank, rank_score = get_rank(img, border)
    if rank == -1:
        best.value = "empty"
        return best
    best.rank = rank
    best.rank_score = rank_score

    # crystalmancer crystal
    # crystalmancer crystal show up in top left portion of the unit
    # image, which is not covered by previous roi
    # so, this step is required
    if best.value == "crystalmancer" and best.variant == "base":
        img1 = crop(img, RECTANGLES["crystalmancer_crystal"])
        hist1 = get_hist(img1)
        hist2 = get_crystal_hist()
        score = 1 - cv2.compareHist(hist1, hist2, HISTCMP_METHOD)
        if score >= 0.1:
            best.variant = "with_crystal"
    return best


def get_unit_by_rect(
    img: MatLike,
    rect: tuple[int, int, int, int],
    choices: List[str],
    check_curse: bool = False,
) -> Unit:
    x, y, w, h = rect
    unit_img: MatLike = img[y : y + h, x : x + w]
    unit = get_unit(unit_img, choices, check_curse=check_curse)
    unit.rect = rect
    return unit


def get_unit_rect_list() -> List[tuple[int, int, int, int]]:
    # returns a list of 15 rectangles for each unit
    # hard coded values, only works for 480x800 resolution
    # TODO: add top left corner detection
    out: List[tuple[int, int, int, int]] = []
    for col in range(3):
        for row in range(5):
            x = UNIT_START_X + row * UNIT_W
            y = UNIT_START_Y + col * UNIT_H
            out.append((x, y, UNIT_W, UNIT_H))
    return out


def get_all_units(
    img: MatLike, choices: List[str], check_curse: bool = False
) -> List[Unit]:
    rect_list = get_unit_rect_list()
    units = [
        get_unit_by_rect(img, r, choices, check_curse=check_curse) for r in rect_list
    ]
    return units


def draw_units(img: MatLike, units: List[Unit]) -> None:
    for u in units:
        x, y, w, h = u.rect
        if u.cursed:
            cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 255), 3)
        x += 3
        y += 3
        if u.value == "empty":
            continue
        color = (0, 255, 0)
        draw = partial(draw_text_with_background, img, font_scale=0.8, color=color)
        draw(u.value[:6], (x, y))  # truncated
        draw(u.variant[:6], (x, y + 10))  # truncated
        draw(str(int(u.score * 100)) + "%", (x, y + 20))
        draw("rank" + str(u.rank), (x, y + 30))
        draw(str(int(u.rank_score * 100)) + "%", (x, y + 40))
