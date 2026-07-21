from cv2.typing import MatLike

from rr.constants import ONE_WAY_WILDCARD_UNITS, TWO_WAY_WILDCARD_UNITS
from rr.vision.types import Unit
from rr.vision.utils import draw_arrow


def get_is_mergable_by_name(name1: str, name2: str):
    if name1 in TWO_WAY_WILDCARD_UNITS:
        return True
    if name2 in TWO_WAY_WILDCARD_UNITS:
        return True
    if name1 in ONE_WAY_WILDCARD_UNITS:
        return True
    return name1 == name2


def get_merges(
    all_units: list[Unit],
) -> list[tuple[Unit, Unit]]:
    # filter out empty tiles and units with invalid rank
    non_empty_units = [
        u for u in all_units if u.value != "empty" and u.rank >= 1 and not u.is_blocked
    ]
    pairs: list[tuple[Unit, Unit]] = []
    for u1 in non_empty_units:
        for u2 in non_empty_units:
            # can't merge with self
            if id(u1) == id(u2):
                continue
            # requires to merge with same rank
            if u1.rank != u2.rank:
                continue
            if u1.rank >= 7:
                continue
            # requires the unit type to be meragable
            if not get_is_mergable_by_name(u1.value, u2.value):
                continue
            pairs.append((u1, u2))
    return pairs


def draw_merges(img: MatLike, pairs: list[tuple[Unit, Unit]]):
    for pair in pairs:
        x, y, w, h = pair[0].rect
        x1, y1, w1, h1 = pair[1].rect
        p1 = (x + w // 2, y + h // 2)
        p2 = (x1 + w1 // 2, y1 + h1 // 2)
        draw_arrow(img, p1, p2)
