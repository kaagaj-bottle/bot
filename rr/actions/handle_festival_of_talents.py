import re
import time

from rr import logger
from rr.action_args import ActionArgs
from rr.actions.utils import get_is_containing_targets
from rr.constants import (
    AD_BUTTON_COLOR2,
    COLLECT_BUTTON_COLOR,
    FESTIVE_CARDS_COLLECTION,
    FESTIVE_CARDS_EXCHANGE,
    FESTIVE_MAGIC_DUST_COST,
)
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.controls.web_controls import scroll_down, scroll_up
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color


def handle_festival_of_talents(action_args: ActionArgs):
    state = action_args.state
    config = action_args.config
    session = action_args.session
    storage = action_args.storage
    ws = action_args.web.ws
    texts = state.texts
    img = state.img

    if state.collect_buttons and state.is_crystal and session.festive_store:
        logger.info("Cancelling purchase with crystals...")
        click_on_rect(ws, state.close_buttons[0][0])
        return True

    if state.is_starry_reward:
        # if starry thing is visible on screen
        # clicking on it will give free rewards
        # available in the current event (as of 2025/07/26) and may be removed in future updates.
        click_on_rect(ws, RECTANGLES["starry_reward"])
        return True

    # unit collections and collection exchange
    targets = {"Unit Cards", "Monster Cards", "Hero Cards"}
    cards = [t for t in texts if t.value in targets]
    collection1 = [t for t in texts if "Collection" in t.value]
    collection0 = [
        t
        for t in texts
        if t.value == "Collections"
        and get_text_has_color(img, t, FESTIVE_CARDS_COLLECTION, 5)
    ]
    exchange = [
        t
        for t in texts
        if "Exchange" in t.value
        and get_text_has_color(img, t, FESTIVE_CARDS_EXCHANGE, 5)
    ]
    if cards and collection0:
        # ref [rr/assets/test_images/festival_of_talents1.png]
        logger.info("Collecting card collection...")
        click_on_text(ws, collection0)
        return True

    if cards and collection1 and not collection0:
        # ref [rr/assets/test_images/festival_of_talents2.png]
        if exchange:
            logger.info("Exchanging card collection...")
            click_on_text(ws, exchange)
            return True
        else:
            logger.info("No card colelction to exchange...")
            click_on_rect(ws, RECTANGLES["back_bottom_left"])
            return True

    # if we have enough talent coins, select magic dust to purchase it
    magic_dust = [t for t in state.texts if re.fullmatch(r".agic .ust", t.value)]
    if state.is_festive_store:
        if state.talent_coins <= FESTIVE_MAGIC_DUST_COST:
            logger.info("Not enough talent coins, Pressing back...")
            click_on_rect(ws, RECTANGLES["back_bottom_left"])
            return True

        # check for magic_dust at current position first
        if magic_dust:
            logger.info("Exchanging talent coins for magic dust...")
            click_on_text(ws, magic_dust)
            return True

        same_screen = session.festive_store_last_text == state.texts
        if same_screen:
            if session.festive_store_scroll_up:
                # already scrolled up and hit top, exit
                logger.info("Pressing back from festive store...")
                click_on_rect(ws, RECTANGLES["back_bottom_left"])
                return True
            # hit bottom, flip to scroll up
            session.festive_store_scroll_up = True

        session.festive_store_last_text = state.texts.copy()

        if session.festive_store_scroll_up:
            logger.info("Scrolling up in festive store...")
            scroll_up(ws, (250, 350), 300)
        else:
            logger.info("Scrolling down in festive store...")
            scroll_down(ws, (250, 500), 400)
        return True

    # festival rewards collection
    collect = [
        t
        for t in texts
        if t.value in {"Collect", "Collect All"}
        and get_text_has_color(img, t, COLLECT_BUTTON_COLOR, 5)
    ]
    if state.get_is_festive_screen():
        # ref [rr/assets/test_images/festival_of_talents3.png]
        session.festive_store = False
        storage.last_festival_check = time.time()
        storage.save()
        if collect:
            logger.info("Collecting festival rewards...")
            click_on_rect(ws, collect[-1].rect)
            return True
        elif state.is_festive_collection_avail:
            logger.info("More Card Collection available, navigating to collection...")
            click_on_rect(ws, RECTANGLES["festive_card_collection"])
            return True
        elif state.is_festive_spin_notif1:
            logger.info("Spins available, navigaing to carousel...")
            click_on_rect(ws, RECTANGLES["festival_carousel_notif"])
            return True
        elif (
            not config.disable_ads
            and not storage.ads_disabled()
            and state.is_festive_spin_notif2
        ):
            logger.info("Spins available with ads, navigaing to carousel...")
            click_on_rect(ws, RECTANGLES["festival_carousel_notif"])
            return True
        # open festival store
        elif time.time() - storage.last_festival_store_check > 60 * 5:
            logger.info("Opening festival store...")
            click_on_rect(ws, RECTANGLES["festival_store"])
            storage.last_festival_store_check = time.time()
            storage.save()
            session.festive_store = True
            session.festive_store_scroll_up = False
            session.festive_store_last_text = []
            return True
        else:
            logger.info("No more spins or rewards available, pressing back...")
            click_on_rect(ws, RECTANGLES["back_top_left"])
            return True

    if state.get_is_festive_carousal():
        # ref [rr/assets/test_images/festival_of_talents4.png]
        if state.is_festive_spin_avail:
            logger.info("Spinning festival carousel...")
            click_on_rect(ws, RECTANGLES["festive_spin"])
            return True
        elif (
            state.is_more_chips_notif
            and not config.disable_ads
            and not storage.ads_disabled()
        ):
            logger.info("Getting more chips...")
            # here loc for autumn and festive carousel is same so leaving it as it is
            click_on_rect(ws, RECTANGLES["more_chips"])
            return True
        else:
            logger.info("No more spins available, pressing back...")
            click_on_rect(ws, RECTANGLES["back_bottom_left"])
            return True

    # watch ads for more chips
    is_festive_carousel = get_is_containing_targets(
        [t.value for t in texts], [r"Cookies f.r crystals"]
    )
    watch = [
        t
        for t in texts
        if t.value == "Watch Ads" and get_text_has_color(img, t, AD_BUTTON_COLOR2, 5)
    ]
    if is_festive_carousel:
        # ref [rr/assets/test_images/festival_of_talents5.png]
        if watch and not config.disable_ads and not storage.ads_disabled():
            logger.info("Watching Ads...")
            click_on_text(ws, watch)
            return True
        else:
            logger.info("No more ads for chips, closing...")
            click_on_rect(ws, RECTANGLES["close_morechips"])
            return True
    return False
