from cv2.typing import MatLike

from rr.constants import CLAN_ALL_REWARDS, CLOSE_CLAN_CHAT
from rr.labels import RECTANGLES
from rr.vision.shortcuts import get_objects


def get_is_clanchat_open(img: MatLike) -> bool:
    # takes 0.03ms to execute
    # detect if clan chat is open by checking for the close button
    # ref docs\images\clan_chat.png
    return bool(
        get_objects(
            img,
            CLOSE_CLAN_CHAT,
            roi=RECTANGLES["close_clan_chatbox"],
            min_area=150,
        )
    )


def get_clan_all_rwds(img: MatLike) -> bool:
    # takes 0.02ms to execute
    # detect green background of gift icon of top left side, just below recording icon
    # [ref: rr/assets/test_images/clan6.png]
    return bool(
        get_objects(
            img,
            CLAN_ALL_REWARDS,
            roi=RECTANGLES["clan_all_rwds"],
            min_area=10,
        )
    )
