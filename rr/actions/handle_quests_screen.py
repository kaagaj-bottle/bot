import re
import time

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import AD_BUTTON_COLOR2, COLLECT_BUTTON_COLOR
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.controls.web_controls import scroll_down, scroll_up
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color


def handle_quests_screen(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    session = action_args.session
    ws = web.ws

    choose_quest = [t for t in state.texts if t.value == "Choose a quest"]
    select = [t for t in state.texts if t.value == "Select"]
    if choose_quest and select:
        # ref [rr/assets/test_images/quests2.png]
        # always selecting 2nd quest from here
        logger.info("Selecting second quest...")
        click_on_rect(ws, RECTANGLES["super_quest_2"])
        time.sleep(0.2)
        click_on_text(ws, select)
        return True

    if not state.get_is_quests_screen() or state.get_is_modal():
        return False

    primary_quest = [t for t in state.texts if t.value == "Primary quests"]
    if primary_quest and state.super_quest:
        logger.info("Opening super quest...")
        click_on_rect(ws, RECTANGLES["super_quests"])
        return True

    if time.time() - storage.last_quest_check > 60 * 1:
        # if we are in quest screen for more than 1 minute, press back
        logger.info("Pressing back from quest screen")
        click_on_rect(ws, RECTANGLES["back_bottom_left"])
        return True

    watch = [
        t
        for t in state.texts
        if t.value.startswith("Watch")
        and get_text_has_color(state.img, t, AD_BUTTON_COLOR2)
    ]
    if not config.disable_ads and not storage.ads_disabled() and watch:
        click_on_text(ws, watch)
        return True

    # collect color can be yellow, which is locked
    # so filter green collect buttons
    collect = [
        t
        for t in state.texts
        if re.fullmatch("Coll..t", t.value)
        and get_text_has_color(state.img, t, COLLECT_BUTTON_COLOR, threshold=10)
    ]
    if collect:
        if session.quest_selected:
            session.quest_selected = False
        click_on_text(ws, collect)
        return True

    if state.quest_notif:
        # when a quest section like primary or clan is selected on detecting reward avail notif,
        # we might need to scroll to find collect reward button
        # if we just selected this section return to first look if collect is available right there
        # if not scroll down to search collect button
        if not session.quest_selected:
            click_on_rect(ws, state.quest_notif[0][0])
            session.quest_selected = True
        else:
            same_screen = session.last_text == state.texts
            if same_screen:
                # flip scroll direction
                session.scroll_up = not session.scroll_up
            if session.scroll_up:
                logger.info("scrolling up...")
                scroll_up(ws, (20, 350), dist=200)
            else:
                logger.info("scrolling down...")
                scroll_down(ws, (20, 350), dist=200)
        session.last_text = state.texts.copy()
        return True
    logger.info("Pressing back from quest screen")
    click_on_rect(ws, RECTANGLES["back_bottom_left"])
    return True
