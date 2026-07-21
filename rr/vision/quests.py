from cv2.typing import MatLike

from rr.constants import SUPER_QUEST_COLOR
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects


def get_is_super_quest(img: MatLike):
    # detecting top yellow part of first ?
    # ref [rr/assets/test_images/quests1.png]
    # takes 0.015 ms to execute
    return bool(
        get_objects(
            img, SUPER_QUEST_COLOR, 5, roi=RECTANGLES["super_quests"], min_area=10
        )
    )
