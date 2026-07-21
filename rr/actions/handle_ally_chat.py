import time

from rr import logger
from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect
from rr.labels import RECTANGLES
from rr.models import AllyMessage


def update_unit_merge(action_args: ActionArgs):
    """
    enables unit merge on AllyMessage.HELP, disables on AllyMessage.THANKS if PvE booster is enabled,
    and sends acknowledgment
    """
    web = action_args.web
    config = action_args.config
    state = action_args.state
    session = action_args.session
    ws = web.ws
    if config.get_is_pve_booster() and state.ally_chat is not None:
        click_on_rect(ws, RECTANGLES["ingame_chat_bubble"])
        time.sleep(0.2)

        if state.ally_chat == AllyMessage.HELP:
            session.pve_helper_merge_enabled = True
            for _ in range(4):
                click_on_rect(ws, RECTANGLES["quick_chat_help"])
            logger.info("Activating Unit Merge.")
        else:
            session.pve_helper_merge_enabled = False
            for _ in range(4):
                click_on_rect(ws, RECTANGLES["quick_chat_thanks"])
            logger.info("De-activating Unit Merge.")


def close_quick_chat(action_args: ActionArgs):
    # Closes quick-chat window
    web = action_args.web
    config = action_args.config
    state = action_args.state
    if config.get_is_pve_booster() and state.is_quick_chat_open:
        click_on_rect(web.ws, RECTANGLES["ingame_chat_bubble"])
        logger.info("Closing quick chat window")
