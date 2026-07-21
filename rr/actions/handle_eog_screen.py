import re

from rr import logger
from rr.action_args import ActionArgs
from rr.actions.utils import (
    send_crit_to_manager,
    send_eog_stats_to_manager,
    send_worker_online_to_manager,
)
from rr.controls.shortcuts_web import click_on_text
from rr.utils import screenshot


def handle_eog_screen(
    action_args: ActionArgs,
) -> bool:
    web = action_args.web
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    session = action_args.session
    manager = action_args.manager
    ws = web.ws
    if state.is_eog_start:
        storage.shaman_merges = 0
        session.pve_helper_merge_enabled = False
        storage.save()
        if not config.disable_analytics:
            # delay, because it takes time for eog stats to render
            session.is_send_analytics_queued_eog = True
            session.is_send_analytics_queued_eog_dmg = True
        return True

    defeat = [t for t in state.texts if t.value == "DEFEAT"]
    victory = [t for t in state.texts if t.value == "VICTORY"]
    # sometimes detected as Continuc or Cantinuc
    cont = [t for t in state.texts if re.search("C.{1,2}ntinu.", t.value)]
    if (victory or defeat) and cont:
        # ref [rr\assets\test_images\eog0.png]
        if session.is_send_analytics_queued_eog:
            if session.rm_eog.exceeds(3, 60):
                send_eog_stats_to_manager(action_args, manager)
                send_worker_online_to_manager(action_args)
                session.is_send_analytics_queued_eog = False
            else:
                logger.info("Waiting for eog stats to render...")
                return False
        logger.info("Pressing continue...")
        click_on_text(ws, cont)
        return True
    quit_ = [t for t in state.texts if t.value == "Quit"]
    damage = [t for t in state.texts if t.value.startswith("Damage dealt")]
    if (victory or defeat or damage) and quit_:
        # ref [rr\assets\test_images\eog2.png]
        logger.info("Pressing quit...")
        click_on_text(ws, quit_)
        return True
    return False


def handle_eog_damage_screen(action_args: ActionArgs) -> bool:
    state = action_args.state
    session = action_args.session
    manager = action_args.manager
    ws = action_args.web.ws
    config = action_args.config

    damage = [t for t in state.texts if re.fullmatch(r"Damage de.lt", t.value)]
    cont = [t for t in state.texts if re.search("C.{1,2}ntinu.", t.value)]
    if damage and cont:
        # ref [rr\assets\test_images\eog1.png]
        if session.is_send_analytics_queued_eog_dmg:
            if session.rm_eog_damage.exceeds(3, 60):
                screenshot.screenshot_to_file(config.title, f"crit_{state.eog_crit}")
                send_crit_to_manager(action_args, manager)
                session.is_send_analytics_queued_eog_dmg = False
            else:
                logger.info("Waiting for eog damage to render...")
                return False
        logger.info("Pressing continue...")
        click_on_text(ws, cont)
        return True
    return False
