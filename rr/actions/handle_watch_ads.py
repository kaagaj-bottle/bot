import random

from rr import logger
from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect
from rr.labels import RECTANGLES


def handle_watch_ads(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    ws = web.ws
    if not config.disable_ads and not storage.ads_disabled() and state.ads != []:
        click_on_rect(ws, state.ads[0][0])
        return True
    return False


def handle_ads_cookies_accept(action_args: ActionArgs) -> bool:
    ws = action_args.web.ws
    logger.info("Accepting cookies")
    click_on_rect(
        ws,
        random.choice(
            [
                RECTANGLES["unity_ads_cookies_accept"],
                RECTANGLES["unity_ads_cookies_accept1"],
            ]
        ),
    )
    return True
