from cv2.typing import MatLike

from rr.constants import HOME_MAIL_NOTIF_COLOR
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects
from rr.vision.types import Rect


def get_mail_notifs(img: MatLike) -> list[tuple[Rect, float]]:
    return get_objects(img, HOME_MAIL_NOTIF_COLOR, roi=RECTANGLES["hamburger_menu"])
