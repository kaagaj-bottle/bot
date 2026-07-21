from itertools import cycle

import cv2
from cv2.typing import MatLike

from rr.vision.types import Unit

adjacent_tiles = {
    0: [1, 5],
    1: [0, 2, 6],
    2: [1, 3, 7],
    3: [2, 4, 8],
    4: [3, 9],
    5: [0, 6, 10],
    6: [1, 5, 7, 11],
    7: [2, 6, 8, 12],
    8: [3, 7, 9, 13],
    9: [4, 8, 14],
    10: [5, 11],
    11: [6, 10, 12],
    12: [7, 11, 13],
    13: [8, 12, 14],
    14: [9, 13],
}


def dfs(
    unit: Unit,
    visited: set[int],
    units: list[Unit],
    choices: list[str],
    connected_units: list[Unit],
):
    idx = units.index(unit)
    visited.add(idx)
    if unit not in connected_units:
        connected_units.append(unit)

    adjacent_idx = adjacent_tiles[idx]
    # filter visited units
    adjacent_units = [
        units[i] for i in adjacent_idx if i not in visited and units[i].value in choices
    ]

    for adjacent_unit in adjacent_units:
        dfs(adjacent_unit, visited, units, choices, connected_units)


def get_connected_units(units: list[Unit], choices: list[str]):
    connected_groups: list[list[Unit]] = []
    visited: set[int] = set()
    for i, unit in enumerate(units):
        if i not in visited and unit.value in choices:
            connected_units: list[Unit] = []
            dfs(unit, visited, units, choices, connected_units)
            connected_groups.append(connected_units)
    return connected_groups


def draw_connected_units(img: MatLike, connected_units: list[list[Unit]]):
    colors = cycle(
        [
            (255, 255, 0),
            (0, 255, 0),
            (255, 0, 0),
            (255, 0, 255),
        ]
    )
    for group in connected_units:
        color = next(colors)
        for u in group:
            x, y, w, h = u.rect
            cv2.rectangle(img, (x, y), (x + w, y + h), color, 3)
