from cv2.typing import MatLike

from rr.constants import WHITE
from rr.vision.shortcuts import get_objects
from rr.vision.utils import vh, vw


def get_dungeon_down_arrows(img: MatLike):
    # takes 0.27ms to execute
    roi = vw(img, 80), 0, vw(img, 20), vh(img, 100)
    return get_objects(
        img,
        WHITE,
        templates=["arrow_down"],
        hash_threshold=15,
        color_threshold=0,
        min_area=40,
        roi=roi,
        min_aspect_ratio=1.0,
    )
