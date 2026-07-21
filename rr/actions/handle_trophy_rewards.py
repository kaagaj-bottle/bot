import random
import re
import time

from rr.action_args import ActionArgs
from rr.constants import TROPHY_REWARD
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color


def handle_trophy_rewards(action_args: ActionArgs):
    web = action_args.web
    state = action_args.state
    texts = state.texts
    ws = web.ws
    reward = [
        t
        for t in texts
        if re.search("Reward", t.value)
        and get_text_has_color(state.img, t, TROPHY_REWARD, 5)
    ]
    collect = [t for t in texts if t.value == "Collect"]
    # select rewards
    if reward and collect:
        # ref: rr\assets\test_images\festival_of_talents6.png
        rect = random.choice(
            [
                RECTANGLES["event_card1"],
                RECTANGLES["reward1"],
            ]
        )
        click_on_rect(ws, rect)
        time.sleep(0.3)
        click_on_text(ws, collect)
        return True

    choose = state.get_is_text("Choose your") and state.get_is_text("reward!")
    if choose:
        click_on_rect(ws, RECTANGLES["leg_reward_1"])
        return True

    leaderboards = [t for t in texts if re.fullmatch(r"Leader..ards", t.value)]
    collect = [t for t in texts if t.value in ["Collect", "Select"]]
    if leaderboards:
        # collect rewards if there's any available
        if collect:
            click_on_text(ws, collect)
            return True
        else:
            click_on_rect(ws, RECTANGLES["back_bottom_left"])
            return True
    return False
