import os
import time
from datetime import datetime, timedelta

from pydantic import TypeAdapter

from rr import action_args, logger
from rr.constants import SCREEN_RESOLUTION, USER_PROFILES_DIR
from rr.events import raise_on_exit
from rr.models import BotConfig, LocalStorage, Session
from rr.rr_manager.helper import Manager
from rr.utils.brave import seed_brave_preferences
from rr.utils.processes import get_browser_process, get_free_port
from rr.utils.window_arrangement import change_resolution, ensure_scale_100
from rr.web import Web
from rr.window_manager_utils import position_browser
from rr.workers.bot import BotWorkerSignals


def initiate_game_startup_sequence(
    session: Session,
    signals: BotWorkerSignals,
    config: BotConfig,
    manager: Manager,
    storage: action_args.LocalStorage,
    web: Web,
):
    logger.info("Resetting the current session and storage.")
    logger.info("Initiating game start sequence...")
    logger.info("Getting account from manager...")
    account = manager.get_account(session.worker_id)
    logger.info("Success.")

    session.account = account
    session.account_id = account["id"] or -1
    session.email = account["email"]
    session.password = account["password"]
    session.trophies = account["trophies"]
    session.crit = account["crit"]
    config.clan = account["clan"] if account["clan"] else ""

    new_account = (
        True if session.account_id != storage.card_scanned_account_id else False
    )
    signals.account_changed.emit(
        account["id"],
        account["email"],
        "web_game",
        new_account,
        session.worker,
        config.clan,
    )
    logger.info("Success.")
    raise_on_exit()

    delta_adapter = TypeAdapter(timedelta)
    date_adapter = TypeAdapter(datetime)

    duration = delta_adapter.validate_python(account["play_duration"]).total_seconds()
    timestamp_worker_assigned = date_adapter.validate_python(
        account["date_worker_assigned"]
    ).timestamp()
    session.play_until = timestamp_worker_assigned + duration
    logger.info("Play until set.")
    if account["date_last_store_bells_collected"] is not None:
        dt = datetime.fromisoformat(
            account["date_last_store_bells_collected"].replace("Z", "+00:00")
        )
        # how many seconds ago it was
        session.last_bells_collected = dt.timestamp()
    config.title = f"{account['id']}:{account['email']}"
    # find existing browser instance and attempt to get its port
    port, process = get_browser_process(USER_PROFILES_DIR / account["email"])
    if port == -1:
        config.port = get_free_port()
        change_resolution(*SCREEN_RESOLUTION)
        ensure_scale_100()
        logger.info(f"Browser instance initiating with port: {config.port}")
        if delete_preferences(f"{USER_PROFILES_DIR}/{session.email}"):
            logger.info("Preferences file deleted.")
        else:
            logger.info("Preferences file not found, already clean")
        # Pre-seed Brave Preferences before launch so Brave loads them on startup
        if not seed_brave_preferences(f"{USER_PROFILES_DIR}/{session.email}"):
            logger.warning(
                "Brave preferences seeding failed — startup popups may not be suppressed."
            )
        if web.launch_browser():
            logger.info("Browser launched with seeded preferences.")
        if web.get_is_logged_in():
            logger.info("Account already logged in.")
        else:
            if web.login():
                logger.info("Successfully logged in.")
        if time.time() - session.last_bells_collected > 60 * 60 * 24 * 30:  # 30 days
            web.collect_magic_bells()

        # Launch web game
        logger.info("Launching web game...")
        if not web.launch_game():
            logger.error("Failed to launch web game")
            return False
        logger.info("Web game launched successfully.")
        web.create_web_socket_connection()
    else:
        logger.info(f"Found existing browser instance running at port: {port}")
        config.port = port
        web.brave_process = process
        web.connect_to_existing_browser_instance()
        web.create_web_socket_connection()
    position_browser(config)
    raise_on_exit()


def reset_session(last_session: Session):
    default = Session(
        prod=True,
        server=last_session.server,
        worker=last_session.worker,
        worker_id=last_session.worker_id,
        screenshot_ssh_host=last_session.screenshot_ssh_host,
        screenshot_ssh_user=last_session.screenshot_ssh_user,
        screenshot_ssh_pass=last_session.screenshot_ssh_pass,
    )
    for field, value in default:
        setattr(last_session, field, value)


def reset_config(
    last_config: BotConfig,
):
    default = BotConfig().load(last_config.worker)
    for field, value in default:
        setattr(last_config, field, value)


def reset_storage(last_storage: LocalStorage):
    default = LocalStorage(worker=last_storage.worker)
    for field, value in default.model_dump().items():
        setattr(last_storage, field, value)
    last_storage.save()


def delete_preferences(user_data_dir: str) -> bool:
    # delete preferences file if it already exists
    # this is done to change the preference file as we change settings afterwards
    # as if preference file exists, settings may not change
    prefs_path = os.path.join(user_data_dir, "Default", "Preferences")
    if os.path.exists(prefs_path):
        os.remove(prefs_path)
        return True
    return False
