import re
import time
from datetime import datetime, timezone

import httpx

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import CARDS
from rr.rr_manager.helper import Manager
from rr.rr_manager.requests import (
    CreateGameSchema,
    PartialUpdateAccountSchema,
    PartialUpdateWorkerSchema,
)
from rr.utils.cards import get_deck_code


def send_eog_stats_to_manager(
    action_args: ActionArgs,
    manager: Manager,
):
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    session = action_args.session

    data_eog = PartialUpdateAccountSchema()
    if state.eog_trophy > 0:
        data_eog["trophies"] = state.eog_trophy
    if state.eog_winrate > 0:
        data_eog["winrate"] = state.eog_winrate / 100
    if session.season_pass_level > 0:
        data_eog["season_pass_level"] = session.season_pass_level

    if data_eog != PartialUpdateAccountSchema():
        try:
            logger.info("Sending eog data to manager...")
            manager.api_client.core_api_partial_update_account(
                {"id": session.account["id"]}, data_eog
            )
        except httpx.HTTPError as e:
            logger.info("Skipping...")
            logger.error(f"Error: {e}")

    try:
        logger.info("Sending game data to manager...")
        deck_code = get_deck_code([card.unit_name for card in storage.current_deck])
        data_game = CreateGameSchema(
            {
                "account_id": session.account["id"],
                "is_victory": state.get_is_victory(),
                "mode": "PVE" if config.game_mode == "pve" else "PVP",
                "shaman_merges": storage.shaman_merges,
                "deck": deck_code,
            }
        )

        manager.api_client.core_api_create_game(data_game)
    except httpx.HTTPError as e:
        logger.info("Skipping...")
        logger.error(f"Error: {e}")


def send_crit_to_manager(
    action_args: ActionArgs,
    manager: Manager,
):
    state = action_args.state
    session = action_args.session
    data_eog = PartialUpdateAccountSchema()
    if state.eog_crit > 200:
        data_eog["crit"] = state.eog_crit
    if data_eog != PartialUpdateAccountSchema():
        try:
            logger.info("Sending crit to manager...")
            manager.api_client.core_api_partial_update_account(
                {"id": session.account["id"]}, data_eog
            )
        except httpx.HTTPError as e:
            logger.info("Skipping...")
            logger.error(f"Error: {e}")


def send_legendries_count_to_manager(action_args: ActionArgs):
    session = action_args.session
    manager = action_args.manager

    card_data = PartialUpdateAccountSchema()
    if session.legendary_cards_count > 0:
        card_data["legendary_card_count"] = session.legendary_cards_count

    if card_data != PartialUpdateAccountSchema():
        try:
            logger.info("Sending legendaries cards count to manager...")
            manager.api_client.core_api_partial_update_account(
                {"id": session.account["id"]}, card_data
            )
        except httpx.HTTPError as e:
            logger.info("Skipping...")
            logger.error(f"Error: {e}")


def send_worker_online_to_manager(
    action_args: ActionArgs,
):
    storage = action_args.storage
    session = action_args.session
    manager = action_args.manager
    worker_id = session.worker_id

    if worker_id and worker_id > 0:
        try:
            logger.info("Sending worker online status to rr_manager...")
            online_data = PartialUpdateWorkerSchema(
                date_last_played=datetime.now(timezone.utc)
                .isoformat(timespec="milliseconds")
                .replace("+00:00", "Z"),
            )
            manager.api_client.core_api_partial_update_worker(
                {"id": worker_id}, online_data
            )
        except httpx.HTTPError as e:
            logger.info("Skipping...")
            logger.error(f"Error: {e}")
        storage.last_online_analytics = time.time()
        storage.save()


def send_resources_to_manager(action_args: ActionArgs):
    state = action_args.state
    storage = action_args.storage
    session = action_args.session
    manager = action_args.manager
    account_id = session.account["id"]
    if account_id and account_id > 0:
        data = PartialUpdateAccountSchema()
        if state.gold > 0:
            data["gold"] = state.gold
        if state.crystals > 0:
            data["crystals"] = state.crystals
        if state.magic_dust > 0:
            data["magic_dust"] = state.magic_dust
        if session.cards and storage.card_scanned_account_id == session.account_id:
            data["cards"] = [
                {"name": c.unit_name, "is_legendary": CARDS[c.unit_name]}
                for c in session.cards
            ]
        if session.heroes and storage.card_scanned_account_id == session.account_id:
            data["heroes"] = [c.unit_name for c in session.heroes]
        if session.magic_bells > 0:
            data["magic_bells"] = session.magic_bells
        if session.clan_coins > 0:
            data["clan_coins"] = session.clan_coins
        if session.essence > 0:
            data["essence"] = session.essence
        if session.perk_frgmnt > 0:
            data["perk_frgmnt"] = session.perk_frgmnt
        if session.rune_keys > 0:
            data["rune_keys"] = session.rune_keys
        if session.faction_cores.fa > 0:
            data["fa_cores"] = session.faction_cores.fa
        if session.faction_cores.mc > 0:
            data["mc_cores"] = session.faction_cores.mc
        if session.faction_cores.ts > 0:
            data["ts_cores"] = session.faction_cores.ts
        if session.faction_cores.kl > 0:
            data["kl_cores"] = session.faction_cores.kl
        if session.faction_cores.dd > 0:
            data["dd_cores"] = session.faction_cores.dd
        if session.player_id:
            data["account_id"] = session.player_id
        if session.screenshot:
            data["screenshot"] = session.screenshot
        if session.last_bells_collected > 0:
            data["date_last_store_bells_collected"] = (
                datetime.fromtimestamp(session.last_bells_collected, timezone.utc)
                .isoformat(timespec="milliseconds")
                .replace("+00:00", "Z")
            )

        if data != PartialUpdateAccountSchema():
            try:
                logger.info(
                    "Sending gold, crystals, magic dust, cards, magic bells and clan coins data to rr_manager..."
                )
                manager.api_client.core_api_partial_update_account(
                    {"id": account_id}, data
                )
            except httpx.HTTPError as e:
                logger.info("Skipping...")
                logger.error(f"Error: {e}")
            storage.last_home_analytics = time.time()
            storage.save()


def get_is_containing_targets(texts: list[str], targets: list[str]) -> bool:
    for pattern in targets:
        regex = re.compile(pattern)  # compile regex pattern
        if not any(regex.search(text) for text in texts):
            return False  # if this pattern matches no text, fail
    return True
