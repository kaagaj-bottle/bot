import random
import re
from functools import partial

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import (
    AD_BUTTON_COLOR,
    COLLECT_BUTTON_COLOR,
    COLLECT_BUTTON_COLOR1,
    EPIC_GIFT_COLLECT_COLOR,
    LEGENDARY_CARDS_COST,
    PREFERENCE_UNITS,
)
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.controls.web_controls import click, scroll_down, scroll_up
from rr.labels import RECTANGLES
from rr.vision.store import get_is_store_sales_active
from rr.vision.texts import get_text_has_color


def handle_store_workshop(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    session = action_args.session
    img = state.img
    ws = web.ws
    texts = state.texts

    if not session.exchange_magic_dust:
        # it is set to false, as we arenot currently exchanging magic dust for legendries
        # if we want to enable magic dust exchange, just remove this
        return False

    # magic dust exchange, step 2
    # confirming exchange
    exchange_1000 = [
        t
        for t in texts
        if t.value.startswith("Exchange")
        and t.value.endswith("1000")
        and get_text_has_color(img, t, COLLECT_BUTTON_COLOR)
    ]
    if (
        state.get_is_text("Magic")
        and state.get_is_text("Dust")
        and state.get_is_modal()
        and exchange_1000
    ):
        logger.info("Exchanging 1000 magic dust for a legendary card...")
        click_on_text(ws, exchange_1000)
        click(ws, (100, 100))
        logger.info("Workshop tasks complete.")
        return True

    # check if we have enough
    # magic dust available
    if state.magic_dust < 1000:
        return False

    # if not in store tab, do nothing
    if not state.get_is_store_screen():
        return False

    # if store disabled
    # go back to home
    if config.disable_store:
        nav_rect = state.get_nav_rect("battle")
        if nav_rect:
            # return to home screen
            click_on_rect(ws, nav_rect)
        return True

    # navigate to workshop tab
    if not state.is_store_workshop_active:
        click_on_rect(ws, RECTANGLES["store_workshop"])
        return True

    # magic dust exchange, step 1
    # clicking exchange button
    if state.is_magic_dust_exchange:
        logger.info("Magic Dust exchange available...")
        click_on_rect(ws, RECTANGLES["magic_dust_exchange"])
        return True
    else:
        # no tasks are available
        logger.info("Magic dust exchange not available. Workshop tasks complete.")
        return False


def handle_store_primary(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    session = action_args.session
    img = state.img
    ws = web.ws
    texts = state.texts

    # this handles confirm purchase dialog of daily offers
    # TODO: check reserve gold
    confirm = [t for t in texts if t.value == "Confirming purchase"]
    if confirm:
        if state.collect_buttons:
            logger.info("Confirming purchase...")
            click_on_rect(ws, state.collect_buttons[0][0])
        else:
            logger.negative("Gold not enough to purchase.")
            click_on_rect(ws, state.close_buttons[0][0])
        return True

    # free gift
    gift = [
        t
        for t in texts
        if re.fullmatch(r"(Epic\n)?Gi[fl]t", t.value)
        and (
            get_text_has_color(img, t, COLLECT_BUTTON_COLOR1, 5)
            or get_text_has_color(img, t, COLLECT_BUTTON_COLOR, 5)
            or get_text_has_color(img, t, EPIC_GIFT_COLLECT_COLOR, 5)
        )
    ]
    if gift:
        logger.info("Claiming free gift from store...")
        click_on_text(ws, gift)
        return True

    # if not in store tab, do nothing
    if not state.get_is_store_screen() and not state.is_store_primary_active:
        return False

    # wait for gold to be visible
    if state.gold <= -1:
        return True

    # if store disabled or all tasks have been complete
    # go back to home
    tasks_complete = partial(
        session.get_is_store_tasks_complete,
        config.disable_ads or storage.ads_disabled(),
    )
    if config.disable_store or tasks_complete():
        nav_rect = state.get_nav_rect("battle")
        if nav_rect:
            # return to home screen
            click_on_rect(ws, nav_rect)
        return True

    # navigate to primary tab
    if not state.is_store_primary_active:
        logger.info("Navigating to primary tab of store...")
        click_on_rect(ws, RECTANGLES["store_primary"])
        return True

    # set scroll direction flags
    if (
        state.get_is_text("Avatars and")
        or state.get_is_text("Legend Mtedils")
        or state.get_is_text("Legend Store")
    ):
        session.store_scroll_direction = "up"
    # Daily offers
    if state.get_is_text("...ly offers"):
        session.store_scroll_direction = "down"

    # sales, free gift
    collect = [t for t in texts if t.value == "Collect"]
    if collect:
        logger.info("Claiming free gift from store...")
        click_on_text(ws, collect)
        return True

    # random roulette
    rhandum = [t for t in texts if t.value == "Rhandum Roulette"]
    complete = [t for t in texts if t.value == "Update in"]
    watch = [
        t for t in texts if t.value.replace("\n", " ").strip().startswith("Watch Ads")
    ]
    spin = [t for t in texts if t.value.startswith("Spin")]
    if rhandum and complete and not session.store_rhandom_roulette:
        logger.info("Rhandum roulette task complete.")
        session.store_rhandom_roulette = True
        session.store_scroll_direction = "up"
        if tasks_complete():
            nav_rect = state.get_nav_rect("battle")
            if nav_rect:
                # return to home screen
                click_on_rect(ws, nav_rect)
            return True

    if (
        not config.disable_ads
        and not storage.ads_disabled()
        and rhandum
        and (watch or spin)
    ):
        logger.info("Watching random roulette ad...")
        click_on_text(ws, watch if watch else spin)
        logger.info("Rhandum roulette task complete.")
        session.store_rhandom_roulette = True
        return True

    # if store cards with crystals is high, it's probably crystal section
    crystals = [c for c in state.store_cards if c.currency == "crystal"]
    is_daily_offers = len(state.store_cards) == 6 and len(crystals) <= 2

    # buy items from daily offer
    if is_daily_offers and not session.store_daily_offer:
        reserve = config.reserve_gold
        active = [c for c in state.store_cards if c.is_active]
        units = [c for c in active if c.is_unit]
        units_to_buy = [c for c in units if (c.unit_name in PREFERENCE_UNITS)]
        legendary_units = [c for c in active if (c.value == LEGENDARY_CARDS_COST)]
        gifts = [c for c in state.store_cards if c.is_gift]
        gold = [c for c in (units_to_buy + legendary_units) if c.currency == "gold"]
        affordable = [
            c
            for c in gold
            if (c in legendary_units and state.gold - c.value >= 0)
            or (c not in legendary_units and state.gold - c.value >= reserve)
        ]
        collected = [c for c in state.store_cards if not c.is_active]
        complete = [c for c in collected if c.currency != "crystal"]
        logger.info(f"({len(complete)}/6) daily offers complete.")

        if not gifts and len(units_to_buy) == 0 and len(legendary_units) == 0:
            session.store_daily_offer = True
            logger.info("Daily offers task complete.")
            if tasks_complete():
                nav_rect = state.get_nav_rect("battle")
                if nav_rect:
                    # return to home screen
                    click_on_rect(ws, nav_rect)
                return True
            return True

        # redeem free gift in daily offer
        if gifts:
            logger.info("Clamining free daily offer gift...")
            click_on_rect(ws, gifts[0].rect, delay=2)
            return True

        if affordable:
            click_on_rect(ws, affordable[0].rect)
            return True
        else:
            logger.error("Bot can not afford any more daily offers.")
            session.store_daily_offer = True
            session.store_daily_offer_refresh = True
            if tasks_complete():
                nav_rect = state.get_nav_rect("battle")
                if nav_rect:
                    # return to home screen
                    click_on_rect(ws, nav_rect)
                return True
            return True

    # refresh store if daily offers are redeemed
    # detected as '‘Watch Ads\n03:'
    refresh = [t for t in texts if re.search(".{0,1}Watch Ads", t.value)]
    refresh1 = [
        t
        for t in texts
        if t.value == "Refresh" and get_text_has_color(img, t, COLLECT_BUTTON_COLOR)
    ]
    active_refresh = [
        t
        for t in texts
        if re.search("Watch Ads", t.value)
        and get_text_has_color(img, t, AD_BUTTON_COLOR, 5)
    ]
    if (
        refresh
        and not active_refresh
        and not refresh1
        and not session.store_daily_offer_refresh
    ):
        logger.info("Daily offer refresh not available. Task complete.")
        session.store_daily_offer_refresh = True
        if tasks_complete():
            nav_rect = state.get_nav_rect("battle")
            if nav_rect:
                # return to home screen
                click_on_rect(ws, nav_rect)
            return True

    if (
        (active_refresh or refresh1)
        and session.store_daily_offer
        and not session.store_daily_offer_refresh
    ):
        if not config.disable_ads and not storage.ads_disabled():
            logger.info("Refreshing daily offers...")
            if active_refresh:
                click_on_text(ws, active_refresh)
            else:
                click_on_text(ws, refresh1)
            # TODO: send daily offer refresh
            session.store_daily_offer = False
        return True

    # scroll up/down
    if session.store_scroll_direction == "up":
        scroll_up(ws, (20, 350), dist=200, duration=400)
    else:
        scroll_down(ws, (20, 350), dist=200, duration=400)
    return True


def handle_store_sales(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    ws = web.ws
    texts = state.texts
    session = action_args.session
    storage = action_args.storage

    # screen is moved to the lower part
    # scroll up so that watch ads text is detected\
    offer = [t for t in state.texts if "offer" in t.value.lower()]
    star_chest = [t for t in state.texts if "star chest" in t.value.lower()]
    if offer or star_chest:
        logger.info("Scrolling up...")
        scroll_up(ws, (20, random.randint(50, 200)), dist=200, duration=400)

    week_star = [t for t in texts if t.value == "Star of the Week"]
    if (
        state.get_is_store_screen()
        and get_is_store_sales_active(state.img)
        and not week_star
    ):
        logger.info("Scrolling up...")
        scroll_up(ws, (20, random.randint(50, 200)), dist=200, duration=400)
        return True
    # if not in store screen and not in everwinning roulette screen
    if not (
        state.get_is_everwinning_roulette()
        or state.get_is_store_screen()
        or state.get_is_evr_store()
    ):
        return False

    collect = [t for t in texts if t.value == "Collect"]
    watch_ads = [t for t in texts if "Watch" in t.value]
    spin = [
        t
        for t in texts
        if t.value == "Spin" and get_text_has_color(state.img, t, COLLECT_BUTTON_COLOR)
    ]
    roulette = [t for t in texts if t.value == "Star of the Week"]

    if spin:
        logger.info("Clicking on spin...")
        click_on_text(ws, spin)
        return True

    if (state.get_is_everwinning_roulette() or state.get_is_evr_store()) and (
        config.disable_ads or storage.ads_disabled()
    ):
        session.ever_winning_roulette = True
        logger.info("Ads disabled, clicking on back button...")
        click_on_rect(ws, RECTANGLES["evr_back_button"])
        return True

    if state.get_is_everwinning_roulette() and not (
        state.is_store_sales_active or watch_ads or spin
    ):
        session.ever_winning_roulette = True
        logger.info("Everwinning task complete, clicking on back button...")
        click_on_rect(ws, RECTANGLES["evr_back_button"])
        return True

    if state.get_is_evr_store():
        if session.ever_winning_roulette:
            logger.info("Clicking on back button from everwinning store...")
            click_on_rect(ws, RECTANGLES["evr_back_button"])
            return True
        else:
            logger.info("Opening everwinning roulette...")
            click_on_rect(ws, RECTANGLES["open_ever_roulette"])
            return True

    if collect:
        logger.info("Clicking on Collect...")
        click_on_text(ws, collect)
        return True

    if not session.ever_winning_roulette and roulette:
        logger.info("Opening everwinning store...")
        rect = roulette[0].rect
        x, y, w, h = rect
        adjusted_rect = (x, y + 100, w, h)
        click_on_rect(ws, adjusted_rect)
        return True

    tasks_complete = partial(
        session.get_is_store_tasks_complete,
        config.disable_ads or storage.ads_disabled(),
    )
    if (config.disable_store or tasks_complete()) and state.get_is_store_screen():
        if state.get_is_store_screen():
            nav_rect = state.get_nav_rect("battle")
            if nav_rect:
                # return to home screen
                click_on_rect(ws, nav_rect)
            return True
        if state.get_is_everwinning_roulette():
            logger.info("Store task complete, clicking on back button...")
            click_on_rect(ws, RECTANGLES["evr_back_button"])
            return True

    if (
        not config.disable_ads
        and not storage.ads_disabled()
        and watch_ads
        and (state.get_is_everwinning_roulette() or state.is_store_sales_active)
    ):
        logger.info("Clicking on Watch Ads...")
        click_on_text(ws, watch_ads)
        return True

    if not state.is_store_sales_active and not session.ever_winning_roulette:
        logger.info("Clicking on sales tab of store...")
        click_on_rect(ws, RECTANGLES["store_sales"])
        return True
