import time

from rr import logger
from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES
from rr.models import Mode
from rr.utils.cards import get_deck_code


def handle_events_screen(action_args: ActionArgs):
    config = action_args.config
    state = action_args.state
    web = action_args.web
    storage = action_args.storage
    texts = state.texts
    ws = web.ws
    if not state.get_is_event_screen():
        return False

    collect = [t for t in texts if t.value == "Collect"]
    if collect:
        click_on_text(ws, collect)
        return True

    if time.time() - storage.last_leg_summ_check > 60 * 20:
        logger.info("Opening Legendary summoning screen...")
        click_on_rect(ws, RECTANGLES["event_leg_summ"])
        return True

    festival = [t for t in texts if t.value == "Festival Points."]
    if festival and time.time() - storage.last_festival_check > 60 * 20:
        # check festival screen every 20 minutes
        click_on_text(ws, festival)
        return True

    dragon_rift = [t for t in texts if t.value == "Wings"]
    deck_code = get_deck_code([card.unit_name for card in storage.current_deck])
    if (
        dragon_rift
        and time.time() - storage.last_dr_rift_check > 60 * 20
        and config.mode == Mode.CRIT_FARM
        and deck_code in ("HunterDryad1", "HunterDryad2")
    ):
        logger.info("Opening dragon rift...")
        click_on_text(ws, dragon_rift)
        storage.last_dr_rift_check = time.time()
        storage.save()
        return True

    nav_rect = state.get_nav_rect("battle")
    if nav_rect:
        # return to home screen
        click_on_rect(ws, nav_rect)
    storage.last_event_check = time.time()
    storage.save()
    return True
