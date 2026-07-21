import time
from typing import Callable

from rr import logger
from rr.action_args import ActionArgs
from rr.actions.utils import send_resources_to_manager, send_worker_online_to_manager
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES
from rr.models import Mode


def handle_home_screen(
    action_args: ActionArgs,
    on_cards_navigate: Callable[[], None],
    on_store_navigate: Callable[[], None],
):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    session = action_args.session
    ws = web.ws
    if not state.get_is_home_screen():
        return False

    # worker online analytics
    if (
        not config.disable_analytics
        and time.time() - storage.last_online_analytics > 60 * 5
    ):
        send_worker_online_to_manager(action_args)

    # store
    nav_rect = state.get_nav_rect("store")
    if (
        not config.disable_store
        and time.time() - storage.last_store_check > 60 * 10  # every 10 minutes
        and nav_rect
    ):
        logger.info("Navigating to store.")
        on_store_navigate()
        click_on_rect(ws, nav_rect)
        return True

    # cards
    nav_rect = state.get_nav_rect("cards")
    if (
        session.account_id != storage.card_scanned_account_id
        and nav_rect
        and config.mode == Mode.CRIT_FARM
        # go to card screen only on crit farm mode
    ):
        click_on_rect(ws, nav_rect)
        on_cards_navigate()
        return True

    # quests
    if (
        not config.disable_rewards
        and time.time() - storage.last_quest_check > 300
        and state.quest_badges
    ):
        logger.info("Quest notification detected.")
        click_on_rect(ws, state.quest_badges[0][0], offset=(-30, 30))
        storage.last_quest_check = time.time()
        storage.save()
        return True

    # birthday rewards
    if (
        not config.disable_rewards
        and state.is_birthday_notif
        and time.time() - storage.last_btday_check > 60 * 5
    ):
        logger.info("Opening birthday rewards screen...")
        click_on_rect(ws, RECTANGLES["birthday_notif"])
        storage.last_btday_check = time.time()
        storage.save()
        return True

    # pass rewards
    if state.is_sp_reward_available and not config.disable_rewards:
        logger.info("Collect reward detected.")
        click_on_rect(ws, RECTANGLES["sp_reward_button"])
        return True

    # mail
    if (
        time.time() - storage.last_mail_check > 300
        and state.mail_notifs
        and not config.disable_rewards
    ):
        logger.info("Opening mail...")
        click_on_rect(ws, state.mail_notifs[0][0])
        storage.last_mail_check = time.time()
        storage.save()
        return True

    # league reward
    if (
        time.time() - storage.last_league_rwd_check > 60
        and state.is_league_notif
        and not config.disable_rewards
    ):
        logger.info("Collecting league reward...")
        click_on_rect(ws, RECTANGLES["league_reward_notif"])
        storage.last_league_rwd_check = time.time()
        storage.save()
        return True

    # event
    nav_rect = state.get_nav_rect("event")
    if (
        time.time() - storage.last_event_check > 300
        and nav_rect
        and not config.disable_rewards
    ):
        click_on_rect(ws, nav_rect)
        return True

    # menu
    if (
        time.time() - storage.last_menu_check > 300
        and state.menu_notifs
        and not config.disable_rewards
    ):
        logger.info("Opening menu...")
        click_on_rect(ws, RECTANGLES["menu_notification_badge"])
        storage.last_menu_check = time.time()
        return True

    if time.time() - storage.last_currencies_check > 300:
        logger.info("Opening currencies screen...")
        if not state.is_currencies_screen_open:
            click_on_rect(ws, RECTANGLES["currencies_toggle"])
            storage.last_currencies_check = time.time()
            return True
    else:
        if state.is_currencies_screen_open:
            logger.info("Closing currency screen...")
            click_on_rect(ws, RECTANGLES["currencies_toggle"])
            return True

    # analytics
    if not config.disable_analytics and time.time() - storage.last_home_analytics > 60:
        logger.info("Sending resources data to manager...")
        send_resources_to_manager(action_args)

    # queue
    if (
        config.get_is_join_clan() and time.time() - storage.last_clan_check > 20 * 60
    ) or config.get_is_pve_booster():
        nav_rect = state.get_nav_rect("clan")
        if nav_rect:
            logger.info("Navigating to clan screen...")
            click_on_rect(ws, nav_rect)
            storage.last_clan_check = time.time()
            storage.save()
            time.sleep(2)  # waiting for clan contents to load
        return True

    if config.game_mode == "pvp":
        pvp = [t for t in state.texts if t.value.lower() in ["pvp", "pup"]]
        if pvp and not state.get_is_modal():
            click_on_text(ws, pvp)
            return True
        return False

    else:
        coop = [t for t in state.texts if t.value.lower() == "co-op"]
        if coop and not state.get_is_modal():
            click_on_text(ws, coop)
            return True
        return False
