import re

from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES


def handle_hero_tavern_screen(action_args: ActionArgs):
    ws = action_args.web.ws
    texts = action_args.state.texts
    hero_tavern = [
        t for t in texts if re.search(r"Activate\s+.{0,2}eroic\s+Pass", t.value)
    ]
    if not hero_tavern:
        return False

    collect_all = [t for t in texts if t.value == "Collect All"]
    if collect_all:
        click_on_text(ws, collect_all)
        return True

    collect = [t for t in texts if t.value == "Collect"]
    if collect:
        click_on_text(ws, collect)
        return True

    click_on_rect(ws, RECTANGLES["back_top_left"])
    return True
