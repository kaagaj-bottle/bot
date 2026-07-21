import re
import time
from collections import deque
from difflib import SequenceMatcher

from rr import logger
from rr.action_args import ActionArgs
from rr.actions.utils import send_worker_online_to_manager
from rr.constants import COLLECT_BUTTON_COLOR
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.controls.web_controls import write
from rr.labels import RECTANGLES
from rr.models import Mode
from rr.vision.texts import get_text_has_color

rate_limit_count = 5
rate_limit_duration = 10
start_attempts = deque[float](maxlen=rate_limit_count)


def handle_treasure_map(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    ws = web.ws
    if config.use_treasure_map and not state.selected_clan_treasure_maps:
        if state.available_clan_treasure_maps:
            logger.info("Selecting treasure map...")
            click_on_rect(ws, state.available_clan_treasure_maps[0][0])
            return True
        else:
            logger.info("No treasure maps available.")
            return False
    if not config.use_treasure_map and state.selected_clan_treasure_maps:
        logger.info("Un-selecting treasure map...")
        click_on_rect(ws, state.selected_clan_treasure_maps[0][0])
        return True
    return False


def handle_clan_screen(action_args: ActionArgs):
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    ws = action_args.web.ws
    texts = action_args.state.texts

    # this handles the Help modal
    if config.get_is_pve_booster():
        if state.get_is_help_modal():
            text = [t for t in texts if re.search(r"[HU][ec]lp", t.value)]
            if handle_treasure_map(action_args):
                return True
            if len(start_attempts) >= rate_limit_count and all(
                [time.time() - t < rate_limit_duration for t in start_attempts]
            ):
                logger.error("Too many attempts to start PvE match. Canceling party...")
                click_on_rect(ws, state.close_buttons[0][0])
                return True
            logger.info("Confirming PvE match request...")
            start_attempts.append(time.time())
            click_on_text(ws, text)
            return True

    # join clan step 3, step 1 and 2 are below clan screen check
    join = [t for t in texts if t.value == "Join"]
    time_before = [t for t in texts if t.value == "Casual"]
    if join and time_before:
        if config.get_is_join_clan():
            click_on_text(ws, join)
        return True

    if not state.get_is_clan_screen():
        return False

    # collect all rewards at once
    if state.clan_all_rewards:
        logger.info("Collecting all clan rewards at once...")
        click_on_rect(ws, RECTANGLES["clan_all_rwds"])
        return True

    # collect free rewards in clan chat
    rewards = [t for t in texts if t.value == "Collect"]
    if rewards and get_text_has_color(state.img, rewards[0], COLLECT_BUTTON_COLOR):
        logger.info("Collecting clan chat reward...")
        click_on_text(ws, rewards)
        return True

    # worker online analytics
    # since analytics is set to False in helper account,
    # send online status without checking it
    if (
        time.time() - storage.last_online_analytics > 60 * 5
        and config.mode == Mode.PVE_HELP
    ):
        send_worker_online_to_manager(action_args)

    clan_search = [t for t in texts if re.fullmatch(r"Clan S[ec]arch", t.value)]
    if clan_search:
        if not config.get_is_join_clan():
            nav_rect = state.get_nav_rect("battle")
            if nav_rect:
                # return to home screen
                click_on_rect(ws, nav_rect)
            return True

        clan_input = [t for t in texts if t.value == "Enter name or ID"]
        if clan_input:
            # join clan step 1
            click_on_text(ws, clan_input)
            time.sleep(2)
            write(ws, config.clan)
            click_on_rect(ws, RECTANGLES["clan_search"])
            return True

        # join clan step 2, step 3 is above clan screen check
        # sequence matcher is used because the ocr is not accurate
        clan_result = [
            t for t in texts if SequenceMatcher(a=config.clan, b=t.value).ratio() > 0.8
        ]
        if not clan_result:
            logger.error("No results found.")
            return True

        click_on_text(ws, clan_result)
        return True

    watch_an_ad = [t for t in texts if t.value == "Watch an ad and receive a"]
    watch = [t for t in texts if t.value == "Watch"]
    if not config.disable_ads and not storage.ads_disabled() and watch_an_ad and watch:
        click_on_text(ws, watch)
        return True

    if (
        time.time() - storage.last_health_check > 60 * 60
        and config.get_is_pve_booster()
    ):
        # open chatbox and send healthcheck message every 1 hour
        logger.info("Opening clan chatbox...")
        click_on_rect(ws, RECTANGLES["open_clan_chatbox"])

        if not state.is_clan_chatbox_open:
            return False

        logger.info("Sending healthcheck message...")
        click_on_rect(ws, RECTANGLES["clan_chatbox"])
        write(ws, ".")
        time.sleep(2)
        click_on_rect(ws, RECTANGLES["send_clan_msg"], delay=2)
        storage.last_health_check = time.time()
        return True

    if state.is_clan_chatbox_open:
        # if clanchat is open, close it.
        logger.info("Closing clan chatbox...")
        click_on_rect(ws, RECTANGLES["close_clan_chatbox"])
        return True

    # this is in chat screen, accept if PvE match request found
    if config.get_is_pve_booster():
        text = [t for t in texts if re.fullmatch("[HU][ec]lp", t.value)]
        if text:
            logger.info("PvE match request found.")
            click_on_text(ws, text)
        return True

    logger.info("Clan task completed, pressing back...")
    nav_rect = state.get_nav_rect("battle")
    if nav_rect:
        # return to home screen
        click_on_rect(ws, nav_rect)
    return True
