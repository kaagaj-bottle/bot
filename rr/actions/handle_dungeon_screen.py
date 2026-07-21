import re
import time

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import LATEST_FLOOR_BUTTON_COLOR
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.controls.web_controls import scroll_down, scroll_up
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color
from rr.vision.types import Text

# ocr is not perfect so we need to use regex matching
# Floor 4 can be detected as Floer ¢
# Floor 7 can be detected as Fleer ¥
floor_txt_patterns = {
    1: r"Fl[oe][oe]r 1",
    2: r"Fl[oe][oe]r 2.*",
    3: r"Fl[oe][oe]r 3.*",
    4: r"Fl[oe][oe]r [4¢].*",
    5: r"Fl[oe][oe]r 5.*",
    6: r"Fl[oe][oe]r 6.*",
    7: r"Fl[oe][oe]r [7F#¥].*",
    8: r"Fl[oe][oe]r 8.*",
    9: r"Fl[oe][oe]r 9.*",
    10: r"Fl[oe][oe]r 10.*",
    11: r"Fl[oe][oe]r 11.*",
    12: r"Fl[oe][oe]r 12.*",
    13: r"Fl[oe][oe]r 13.*",
}


def get_floor_by_text(text: Text):
    for floor, pattern in floor_txt_patterns.items():
        if re.fullmatch(pattern, text.value):
            return floor
    return -1


def handle_dungeon_screen(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    session = action_args.session
    texts = state.texts
    ws = web.ws

    selecting_allies = [t for t in texts if t.value == "Selecting allies"]
    if selecting_allies:
        if config.use_treasure_map and not state.selected_tresure_maps:
            if state.available_tresure_maps:
                logger.info("Selecting treasure map...")
                click_on_rect(ws, state.available_tresure_maps[0][0])
                return True
            else:
                logger.info("No treasure maps available.")
        if not config.use_treasure_map and state.selected_tresure_maps:
            logger.info("Un-selecting treasure map...")
            click_on_rect(ws, state.selected_tresure_maps[0][0])
            return True

        random = [t for t in texts if t.value == "Random"]
        companion = [
            t for t in texts if re.fullmatch("With a clan c[oa]mpanion", t.value)
        ]
        if config.game_mode == "pve":
            if config.pve_mode == "solo" and random:
                click_on_text(ws, random)
            if config.pve_mode == "duo" and companion:
                click_on_text(ws, companion)
        else:
            click_on_rect(ws, state.close_buttons[0][0])
        return True

    dungeons = [t for t in texts if t.value == "Dungeons"]
    if not dungeons:
        return False

    got_it = [t for t in texts if t.value == "Got it"]
    if dungeons and got_it:
        # dungeons are not available yet
        # ref: rr\assets\test_images\dungeons3.png
        session.has_treasure_maps = False
        click_on_rect(ws, state.close_buttons[0][0])
        return True

    if config.get_is_pve_booster():
        click_on_rect(
            ws, RECTANGLES["back_bottom_left"]
        )  # if pve booster then never start dungeons
        return True

    collect = [t for t in texts if t.value == "Collect"]
    if collect:
        click_on_text(ws, collect)
        return True

    treasure_maps = any(re.fullmatch(r"x[^o0]", t.value, re.IGNORECASE) for t in texts)
    if treasure_maps:
        logger.info("Treasure map available...")
        session.has_treasure_maps = True
    else:
        logger.info("No treasure map available...")
        session.has_treasure_maps = False

    if config.game_mode == "pvp":
        click_on_rect(ws, RECTANGLES["back_bottom_left"])
        return True

    loaded = [
        t for t in texts if re.fullmatch(r"(Floor \d+|Chapter \d+|Play)", t.value)
    ]
    if not loaded:
        # there is a delay in dungons load
        logger.info("Screen is loading...")
        return False

    # Find latest floor
    yellow_btn = [
        t
        for t in texts
        if t.value == "Play"
        and get_text_has_color(state.img, t, LATEST_FLOOR_BUTTON_COLOR)
    ]
    latest_floor = -1
    if yellow_btn:
        yellow_btn_y = yellow_btn[0].rect[1]
        # get floor texts that are above the yellow play button
        floor_txts = [
            t for t in texts if t.value.startswith("Fl") and t.rect[1] < yellow_btn_y
        ]
        if floor_txts:
            # get floor just above the yellow play button
            floor_txts.sort(key=lambda t: t.rect[1], reverse=True)
            floor_txt = floor_txts[0]
            latest_floor = get_floor_by_text(floor_txt)

    # if the floor assigned is locked, play latest floor
    if yellow_btn and latest_floor > 0 and config.dungeon_floor > latest_floor:
        logger.info(f"Assigned floor {config.dungeon_floor} is locked.")
        logger.info("Playing latest floor available instead.")
        click_on_text(ws, yellow_btn)
        return True

    # if floor == 0, find press yellow button (latest incomplete floor)
    if config.dungeon_floor == 0:
        if yellow_btn:
            logger.info("Playing latest incomplete floor...")
            click_on_text(ws, yellow_btn)
            return True

    current_floor = [t for t in texts if get_floor_by_text(t) == config.dungeon_floor]
    if current_floor != []:
        logger.info("Getting current floor...")
        _, y, _, _ = current_floor[0].rect  # find y of floor text
        # find play button below floor text
        play = [t for t in texts if t.rect[1] > y and t.value == "Play"]
        play.sort(key=lambda t: t.rect[1])
        if play == []:
            # if play button is not found, scroll down
            logger.info("Play button not found for current floor, scrolling down...")
            scroll_down(ws, (50, 300))
            return True
        logger.info("Playing current floor...")
        click_on_text(ws, play)
        return True

    # if no yellow play button is available (floor complete and next floor not available),
    # play latest available floor
    play = [t for t in texts if t.value == "Play"]
    if config.dungeon_floor == 0 and play:
        logger.info("Playing latest completed floor...")
        click_on_text(ws, play)
        return True

    # if current floor is not found, expand chapters
    # and scroll to last floor on chapter opened
    if state.down_arrows != []:
        logger.info("Opening chapter...")
        click_on_rect(ws, state.down_arrows[0][0])
        time.sleep(0.1)
        scroll_down(ws, (50, 350), dist=220)
        return True

    # if current floor is not found, scroll
    for t in texts:
        floor = get_floor_by_text(t)
        if floor == -1:
            continue
        # scroll up
        if floor > config.dungeon_floor:
            logger.info("Scrolling up in dungeons...")
            scroll_up(ws, (50, 300))
            return True
        # scroll down
        if floor < config.dungeon_floor:
            logger.info("Scrolling down in dungeons...")
            scroll_down(ws, (50, 300))
            return True
    # fallback, press back
    # pressing back and opening co-op from home screen is more reliable than scrolling up
    logger.info("Pressing back from dungeons...")
    click_on_rect(ws, RECTANGLES["back_bottom_left"])
    return True
