import re
import time

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import AD_BUTTON_COLOR1
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color


def handle_card_screen(action_args: ActionArgs) -> bool:
    ws = action_args.web.ws
    state = action_args.state
    if state.division_notification:
        # open division screen if there is division notification
        logger.info("Opening Division Screen...")
        click_on_rect(ws, RECTANGLES["division_button"])
        return True
    return False


def handle_division_screen(action_args: ActionArgs) -> bool:
    # collect all the available rewards from division screen
    ws = action_args.web.ws
    texts = action_args.state.texts
    check_text = {"The collection", "critical damage"}
    division = [t for t in texts if all(txt in t.value for txt in check_text)]

    if not division:
        return False

    collect_all = [t for t in texts if t.value == "Collect All"]
    if collect_all:
        logger.info("Collecting all rewards...")
        click_on_text(ws, collect_all)
        return True

    collect = [t for t in texts if t.value in ["Collect", "Collect All"]]
    if collect:
        logger.info("Collecting reward...")
        click_on_rect(ws, collect[-1].rect)
        return True
    click_on_rect(ws, RECTANGLES["back_bottom_left"])
    return True


def handle_legendary_summ_screen(action_args: ActionArgs) -> bool:
    # ref [rr\assets\test_images\cards19.png]
    # watch ads and press back for now
    # TODO: summon required legendries
    config = action_args.config
    state = action_args.state
    ws = action_args.web.ws
    storage = action_args.storage

    legendary_summ0 = state.get_is_text("Summoning") and state.get_is_text("Units")
    legendary_summ1 = state.get_is_text("Legendary summoning")
    if not (legendary_summ0 or legendary_summ1):
        return False

    watch_ads = [
        t
        for t in state.texts
        if re.search(r"Watch\s+Ads", t.value)
        and get_text_has_color(state.img, t, AD_BUTTON_COLOR1)
    ]
    if watch_ads and not config.disable_ads and not storage.ads_disabled():
        logger.info("Watching legendary summ ads...")
        click_on_text(ws, watch_ads)
        return True
    storage.last_leg_summ_check = time.time()
    storage.save()
    click_on_rect(ws, RECTANGLES["back_top_left_1"])
    logger.info("Pressing back from legendary summ...")
    return True
