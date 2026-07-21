import copy
from collections import deque

from rr.constants import BLOCKED_TILES
from rr.vision.types import Unit


def fix_board_by_history(
    history: deque[list[Unit]],
):
    """
    This function takes the history of the board,
    then fix the latest board based on that data

    For the bot to properly read the board
    We have to look into the past boards
    For example, a cursed tile with multiple modifiers
    """

    # collect tiles that should be cursed from history
    cursed_tiles: list[tuple[int, int]] = []
    crystal_tiles: list[tuple[int, int]] = []
    for i, board in enumerate(history):
        for j, unit in enumerate(board):
            if unit.cursed:
                # assume cursed for 7 more frames
                for k in range(7):
                    cursed_tiles.append((i + k + 1, j))
            if unit.variant == "with_crystal":
                for k in range(3):
                    crystal_tiles.append((i + k + 1, j))
    # fix the current board
    i = len(history) - 1  # latest board
    fixed_board: list[Unit] = []
    for j, unit in enumerate(history[i]):
        cursed = (i, j) in cursed_tiles
        crystal = (
            (i, j) in crystal_tiles
            and unit.value == "crystalmancer"
            and unit.variant == "base"
        )
        if cursed or crystal:
            unit = unit.model_copy()
        if cursed:
            unit.cursed = True
        if crystal:
            unit.variant = "with_crystal"

        fixed_board.append(unit)

    for i, unit in enumerate(fixed_board):
        if unit.value in BLOCKED_TILES:
            unit_history = [board[i] for board in history]

            for u in reversed(unit_history):
                if u.value not in BLOCKED_TILES:
                    copy_u = copy.deepcopy(u)
                    copy_u.is_blocked = True
                    fixed_board[i] = copy_u
                    break

    return fixed_board
