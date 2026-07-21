import re
import time

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import COLLECT_BUTTON_COLOR, EXPEDITION_FREE_REWARD, START_EXPEDITION
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color


def handle_expedition(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    ws = web.ws
    texts = state.texts
    img = state.img

    if (
        state.open_expedition_screen
        and not config.disable_rewards
        and state.get_is_home_screen()
    ):
        # opens expedition screens from home screen
        logger.info("Opening expedition screen...")
        click_on_rect(ws, state.open_expedition_screen[0][0])
        return True

    """claim free gift from mercenary camp"""
    mercenary_camp = [
        t for t in texts if re.fullmatch(r"Mercenary.*", t.value, re.DOTALL)
    ]
    if time.time() - storage.last_free_exp_reward > 300 and mercenary_camp:  # 5 minutes
        # open mercenary camp
        logger.info("Opening Mercenary camp...")
        click_on_text(ws, mercenary_camp)
        storage.last_free_exp_reward = time.time()
        storage.save()

        return True

    # claim free gift
    gift = [
        t
        for t in texts
        if t.value == "Gift"
        and get_text_has_color(img, t, EXPEDITION_FREE_REWARD, threshold=10)
    ]
    offer = [t for t in texts if t.value == "Offers of the Day!"]
    if offer:
        if gift:
            logger.info("Claiming free gift from expedition...")
            click_on_text(ws, gift)
            return True
        else:
            logger.info("No gift available, pressing back.")
            click_on_rect(ws, RECTANGLES["back_bottom_left"])
            return True

    """open expedition and start the expedition"""
    start = [
        t
        for t in texts
        if re.fullmatch("Start", t.value)
        and get_text_has_color(img, t, START_EXPEDITION, threshold=5)
    ]
    if start:
        # start expedition
        logger.info("Adding seeker compass to expedition...")
        click_on_rect(ws, RECTANGLES["add_seeker_compass"])
        time.sleep(0.1)
        logger.info("Starting expedition...")
        click_on_text(ws, start, delay=2)
        return True

    if state.add_expedition_hero:
        # add hero for expedition
        logger.info("Adding hero for expedition...")
        click_on_rect(ws, state.add_expedition_hero[0][0])
        return True

    choose_hero = [t for t in texts if t.value == "Choice of hero"]
    if choose_hero or (state.is_tutorial_msg and state.is_exp_tutorial):
        # select any one of available heroes for expedition
        logger.info("Selecting hero for expedition...")
        if state.exp_hero:
            for _ in range(5):
                click_on_rect(
                    ws,
                    state.exp_hero,
                    delay=25,
                )
        else:
            logger.error("Expedition hero not detected.")
        return True

    if not state.get_is_expedition_screen():
        return False

    if state.expedition:
        logger.info("Opening Expedition...")
        click_on_rect(ws, state.expedition[0][0])
        return True

    rewards = [t for t in texts if t.value in ["Collect", "Collect All"]]
    # this detects expedition at top, which specifies it is expedition screen
    if rewards and get_text_has_color(
        state.img,
        rewards[0],
        COLLECT_BUTTON_COLOR,
    ):
        # collect expedition reward
        logger.info("Collecting expedition reward...")
        click_on_text(ws, rewards, delay=2)
        return True
    logger.info("No expeditions available, Pressing back.....")
    click_on_rect(ws, RECTANGLES["back_bottom_left"])
    return True
