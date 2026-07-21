import numpy as np
from cv2.typing import MatLike
from numpy.typing import NDArray

from rr.constants import COLLECT_BUTTON_COLOR
from rr.vision.shortcuts import get_objects


def get_buttons(
    img: MatLike,
    color: NDArray[np.uint8] = COLLECT_BUTTON_COLOR,
    min_aspect_ratio: float = 2.5,
    max_aspect_ratio: float = -1,
):
    return get_objects(
        img,
        color,
        min_aspect_ratio=min_aspect_ratio,
        max_aspect_ratio=max_aspect_ratio,
    )
