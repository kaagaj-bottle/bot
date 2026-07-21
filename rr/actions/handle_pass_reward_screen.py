import re

from rr.action_args import ActionArgs
from rr.constants import CARD_INFO_BUTTON
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color


def handle_pass_reward_screen(action_args: ActionArgs):
    texts = action_args.state.texts
    ws = action_args.web.ws
    buy_pass = [t for t in texts if t.value == "Buy pass"]
    finish = [t for t in texts if re.fullmatch(r"[WU]ntil the finish:", t.value)]
    if not (finish and buy_pass):
        return False
    collect = [t for t in texts if t.value == "Collect"]
    collect_all = [t for t in texts if t.value == "Collect All"]
    if collect_all:
        click_on_text(ws, collect_all)
        return True
    if collect:
        click_on_text(ws, collect)
        return True
    action_args.session.season_pass_level = action_args.state.get_season_pass_level()
    click_on_rect(ws, RECTANGLES["back_bottom_left"])
    return True


def handle_faction_core_selection(action_args: ActionArgs):
    # select technogenic society faction core if we can select which faction core to receive
    # ref: rr\assets\test_images\faction.png
    state = action_args.state
    texts = action_args.state.texts
    ws = action_args.web.ws
    select_faction = [t for t in texts if t.value == "Select a Faction Core"]
    collect = [
        t
        for t in texts
        if t.value == "Collect reward"
        and get_text_has_color(state.img, t, CARD_INFO_BUTTON, 5)
    ]
    if select_faction:
        if collect:
            click_on_text(ws, collect)
            return True
        click_on_rect(ws, RECTANGLES["technogenic_society_faction"])
        return True
    return False
