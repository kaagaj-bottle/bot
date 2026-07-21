from cv2.typing import MatLike

from rr.constants import SP_REWARD_COLOR
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects


def get_is_sp_reward(img: MatLike):
    obj = get_objects(
        img,
        color=SP_REWARD_COLOR,
        color_threshold=10,
        roi=RECTANGLES["sp_reward_button"],
    )
    return obj != []
