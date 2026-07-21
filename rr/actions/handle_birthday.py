from rr import logger
from rr.action_args import ActionArgs
from rr.constants import COLLECT_BUTTON_COLOR
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.vision.texts import get_text_has_color


def handle_birthday_rewards(action_args: ActionArgs):
    state = action_args.state
    ws = action_args.web.ws

    if not state.get_is_text("Birthday!"):
        return False

    collect = [
        t
        for t in state.texts
        if t.value == "Collect"
        and get_text_has_color(state.img, t, COLLECT_BUTTON_COLOR)
    ]

    if collect:
        logger.info("Collecting birthday rewards...")
        click_on_text(ws, collect)
        return True

    if state.birthday_rewards:
        logger.info("Selecting day with rewards...")
        click_on_rect(ws, state.birthday_rewards[0][0])
        return True
