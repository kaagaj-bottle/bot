import re
import string
import time
from random import choices, randint

from rr import logger
from rr.action_args import ActionArgs
from rr.actions.handle_in_game import merge_units
from rr.constants import COLLECT_BUTTON_COLOR, NAME_EDIT_BUTTON_COLOR
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.controls.web_controls import click, press_enter, write
from rr.events import wait
from rr.labels import RECTANGLES
from rr.utils.profanity import remove_profanity
from rr.vision.buttons import get_buttons
from rr.vision.texts import get_text_has_color


def handle_tutorial(action_args: ActionArgs):
    web = action_args.web
    state = action_args.state
    ws = web.ws
    if state.merges:
        unit1, unit2 = state.merges[0]
        merge_units(ws, unit1, unit2)
        return

    if state.tutorial_hand:
        x, y, _, _ = state.tutorial_hand
        # add random offset (left down of the hand)
        logger.info("Pressing on tutorial pointer...")
        for _ in range(4):
            click(ws, (x - randint(40, 60), y - randint(0, 20)), delay=20)
        return

    if state.is_tutorial_msg:
        logger.info("Pressing anywhere on screen...")
        for _ in range(5):
            click(ws, (350, 350), delay=20)
        return

    if state.mana_btn.is_ready:
        logger.info("Spawning units...")
        for _ in range(4):
            click_on_rect(ws, state.mana_btn.rect)


def handle_tutorial_msg(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    session = action_args.session
    ws = web.ws

    if not state.is_tutorial_msg:
        return False

    # handle faction bonuses tutorial
    if state.faction_tutorial:
        logger.info("Checking Faction Bonuses...")
        click_on_rect(ws, state.faction_tutorial)
        return True

    if state.expedition:
        logger.info("Opening expedition in tutorials...")
        click_on_rect(ws, state.expedition[0][0])
        return True

    # navigate to hero ability tab
    if state.is_hero_ability_avail:
        logger.info("Navigating to hero abilities...")
        click_on_rect(ws, RECTANGLES["hero_abilities"])
        return True

    if state.rift_spell_select:
        logger.info("Selecting spell for dragon rift...")
        click_on_rect(ws, RECTANGLES["spell_select"])
        return True

    if state.open_rift_spells:
        logger.info("Opening spells tab of dragon rift...")
        click_on_rect(ws, RECTANGLES["rift_spell"])
        return True

    # upgrade hero
    upgrade = [
        t
        for t in state.texts
        if t.value == "Upgrade\n1"
        and get_text_has_color(state.img, t, COLLECT_BUTTON_COLOR)
    ]
    if upgrade:
        logger.info("Upgrading hero abilities...")
        click_on_rect(ws, upgrade[-1].rect, delay=2)
        return True

    # edit name
    edit_name = get_buttons(
        state.img,
        NAME_EDIT_BUTTON_COLOR,
        min_aspect_ratio=0.9,
        max_aspect_ratio=1.1,
    )
    confirm = [t for t in state.texts if t.value == "Confirm"]
    if edit_name and confirm:
        # click on edit name
        click_on_rect(ws, edit_name[0][0])
        wait(1)
        # take first part of email
        name = config.title.split("@")[0][:16]  # limit to 16 chars
        # if the name has been attempted to be changed a lot
        # then set a random name
        if session.name_change_attempts.exceeds(3, 10):
            name = "".join(choices(string.ascii_letters, k=16))
        # if name has been recently changed, add 3 digits to end
        # this is to prevent getting stuck if name is already taken
        elif session.name_change_attempts.exceeds(1, 10):
            name = name[:13]  # limit to 13 chars and add 3 digits
            name += str(randint(0, 9))
            name += str(randint(0, 9))
            name += str(randint(0, 9))
        # remove profanity from the name
        name = remove_profanity(name)
        write(ws, name)
        press_enter(ws)
        # confirm
        click_on_text(ws, confirm)
        session.name_change_attempts.add()
        time.time()
        return True
    # press anywhere on screen
    logger.info("Pressing anywhere on screen...")
    click(ws, (350, 350), delay=20)
    return True


def handle_tutorial_hand(action_args: ActionArgs):
    # the tutorial hand is sometimes detected on the loading screen (false positive)
    # only click the tutorial hand if not on the loading screen.
    web = action_args.web
    state = action_args.state
    loading = [t for t in state.texts if re.fullmatch(r".*Loading", t.value)]
    if state.tutorial_hand and not loading:
        x, y, _, _ = state.tutorial_hand
        # add random offset (left down of the hand)
        logger.info("Pressing on tutorial pointer...")
        for _ in range(6):
            click(web.ws, (x - randint(0, 60), y - randint(0, 60)), delay=2)
        return
