import time

from rr import logger
from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect


def handle_perks(action_args: ActionArgs) -> bool:
    state = action_args.state
    session = action_args.session
    ws = action_args.web.ws

    if not state.get_is_card_screen():
        return False

    if state.is_perks_active:
        session.perk_frgmnt = (
            state.magic_dust
        )  # perks frgmnts is displayed in place of magic dust
        logger.info(
            "Essence and perk_frgmnt detection complete, navigating to home screen..."
        )
        # game will start to show magic dust again only when we navigate to cards once
        nav_rect = state.get_nav_rect("cards")
        if nav_rect:
            click_on_rect(ws, nav_rect)
        time.sleep(0.2)
        # now we can safely navigate to home screen
        nav_rect = state.get_nav_rect("battle")
        if nav_rect:
            click_on_rect(ws, nav_rect)
        return True
    return False
