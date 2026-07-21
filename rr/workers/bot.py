import base64
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import cv2
import psutil
from cv2.typing import MatLike
from playwright.sync_api import Error as PlaywrightError
from PyQt6.QtCore import QThread
from websocket import WebSocketConnectionClosedException, WebSocketTimeoutException

from rr import logger
from rr.action_args import ActionArgs
from rr.actions.exceptions import LoginError
from rr.actions.handle_ally_chat import close_quick_chat, update_unit_merge
from rr.actions.handle_birthday import handle_birthday_rewards
from rr.actions.handle_card_screen import (
    handle_card_screen,
    handle_division_screen,
    handle_legendary_summ_screen,
)
from rr.actions.handle_cards import handle_scan_cards
from rr.actions.handle_clan_screen import handle_clan_screen
from rr.actions.handle_community import handle_community_rewards
from rr.actions.handle_daily_rewards_screen import handle_daily_rewards_screen
from rr.actions.handle_deck import handle_build_deck
from rr.actions.handle_dragon_rift import handle_dragon_rift
from rr.actions.handle_dungeon_screen import handle_dungeon_screen
from rr.actions.handle_eog_screen import handle_eog_damage_screen, handle_eog_screen
from rr.actions.handle_events_screen import handle_events_screen
from rr.actions.handle_expedition import handle_expedition
from rr.actions.handle_festival_of_talents import handle_festival_of_talents
from rr.actions.handle_hero_tavern_screen import handle_hero_tavern_screen
from rr.actions.handle_heroes import handle_heroes
from rr.actions.handle_home_screen import handle_home_screen
from rr.actions.handle_in_game import handle_in_game
from rr.actions.handle_knowledge_base import handle_knowledge_base
from rr.actions.handle_legalinfo_screen import handle_legalinfo_screen
from rr.actions.handle_loading_screen import handle_loading_screen
from rr.actions.handle_mail import handle_mail
from rr.actions.handle_overlay_screen import handle_overlay_screen
from rr.actions.handle_pass_reward_screen import (
    handle_faction_core_selection,
    handle_pass_reward_screen,
)
from rr.actions.handle_perks import handle_perks
from rr.actions.handle_quests_screen import handle_quests_screen
from rr.actions.handle_store import (
    handle_store_primary,
    handle_store_sales,
    handle_store_workshop,
)
from rr.actions.handle_terms import handle_terms
from rr.actions.handle_trophy_rewards import handle_trophy_rewards
from rr.actions.handle_tutorial import (
    handle_tutorial,
    handle_tutorial_hand,
    handle_tutorial_msg,
)
from rr.actions.handle_watch_ads import handle_watch_ads
from rr.adb.window import get_window_type_web
from rr.controls.shortcuts_web import click_on_rect
from rr.events import DECK_BUILT_EVENT, pause, wait
from rr.exceptions import BrowserRestartRequired
from rr.logger import create_file_handler, root
from rr.models import (
    BotConfig,
    BotWorkerSignals,
    LocalStorage,
    Mode,
    Session,
    VisionState,
)
from rr.rr_manager.helper import Manager
from rr.screen import get_web_img
from rr.utils.backoff import expo_backoff
from rr.utils.board_history import fix_board_by_history
from rr.utils.scheduling import (
    initiate_game_startup_sequence,
    reset_session,
    reset_storage,
)
from rr.vision.ads import get_ads
from rr.vision.ally_chat import get_ally_chat, get_is_quickchat_open
from rr.vision.birthday import get_birthday_rewards, get_is_birthday_notif
from rr.vision.blue_screen import get_is_blue_screen
from rr.vision.buttons import get_buttons
from rr.vision.card_screen import (
    get_is_division_reward,
    get_is_talent_ascend_complete,
    get_legendary_summ,
)
from rr.vision.cards import (
    draw_cards,
    get_card_count,
    get_cards,
    get_is_next_card_button,
    get_is_perks_active,
)
from rr.vision.clan import get_clan_all_rwds, get_is_clanchat_open
from rr.vision.close_button import get_close_button
from rr.vision.connected_units import draw_connected_units, get_connected_units
from rr.vision.currencies import (
    get_crystals,
    get_currencies,
    get_faction_cores,
    get_gold,
    get_is_currencies_screen,
    get_magic_bells,
    get_magic_dust,
    get_player_id,
)
from rr.vision.daily_rewards import get_is_daily_rewards_frozen
from rr.vision.deck import get_deck
from rr.vision.dragon_rift import (
    get_is_dragon_rift,
    get_is_wing_avail,
    get_rift_level,
    get_rift_open_spell,
    get_rift_spell_select,
)
from rr.vision.dungeons import get_dungeon_down_arrows
from rr.vision.eog_stats import get_eog_crit, get_eog_trophy, get_eog_winrate
from rr.vision.exceptions import (
    BadResolutionError,
    NoMatchingTemplateError,
    TemplateNotFound,
)
from rr.vision.expedition import (
    get_add_expedition_hero,
    get_expedition,
    get_first_exp_hero,
)
from rr.vision.festival_of_talents import (
    get_is_crystal,
    get_is_festive_collection_avail,
    get_is_festive_spin_avail,
    get_is_festive_spin_notif1,
    get_is_festive_spin_notif2,
    get_is_festive_store,
    get_is_more_chips_notif,
    get_is_starry_reward,
    get_talent_coins,
)
from rr.vision.hero_spell import draw_hero_spell, get_hero_spell
from rr.vision.heroes import (
    get_first_hero,
    get_is_hero_ability_avail,
    get_is_hero_upgraded,
    get_is_new_ability_avail,
)
from rr.vision.in_game import get_is_heart, get_is_in_game, get_is_mana_bottle
from rr.vision.knowledge_base import (
    get_more_knowledge,
    get_new_knowledge,
    get_right_arrows,
)
from rr.vision.legal_info import get_is_legalinfo_screen
from rr.vision.mail import get_mail_notifs
from rr.vision.mana_info import draw_mana_info, get_mana_info
from rr.vision.menu import (
    get_community_notifs_badge,
    get_knowledge_base_notifs_badge,
    get_menu_notifs_badge,
    get_settings_notifs_badge,
)
from rr.vision.merges import draw_merges, get_merges
from rr.vision.modifiers import (
    get_is_bad_luck,
    get_is_modifiers_blocked,
    get_is_positive_modifier_select,
)
from rr.vision.nav import draw_nav, get_nav
from rr.vision.notif_badge import (
    get_expedition_notif_badges,
    get_individual_quest_notif_badge,
    get_league_notif_badge,
    get_mail_notif_badges,
    get_quest_notif_badges,
)
from rr.vision.ocr import OCR
from rr.vision.quests import get_is_super_quest
from rr.vision.shortcuts import draw_objects
from rr.vision.sp_reward import get_is_sp_reward
from rr.vision.store import (
    draw_store_cards,
    get_is_magic_dust_exchange,
    get_is_store_primary_active,
    get_is_store_sales_active,
    get_is_store_workshop_active,
    get_store_cards,
)
from rr.vision.terms import get_terms_accept
from rr.vision.texts import draw_texts, get_texts_in_screen
from rr.vision.treasure_maps import (
    get_available_clan_treasure_maps,
    get_available_treasure_maps,
    get_selected_clan_treasure_maps,
    get_selected_treasure_maps,
)
from rr.vision.tutorial import (
    draw_tutorial_hand,
    get_faction_tutorial,
    get_is_tutorial_expedition,
    get_is_tutorial_msg,
    get_tutorial_hand,
)
from rr.vision.types import Card, CardPreset, Text, Unit
from rr.vision.unit_mana_level import (
    draw_unit_mana_level,
    get_unit_mana_level,
    unit_cache,
)
from rr.vision.units import draw_units, get_all_units
from rr.vision.utils import draw_text_with_background, get_img_hash
from rr.vision.wave import draw_wave, get_wave
from rr.web import Web
from rr.window.exceptions import ChromeLegacyWindowNotFoundError, WindowNotFoundError


class BotWorker(QThread):
    def __init__(self, config: BotConfig, storage: LocalStorage, session: Session):
        super().__init__()
        self.signals = BotWorkerSignals()
        self.config = config
        self.storage = storage
        self.session = session
        self.manager = Manager()
        self.ocr = OCR()

        # stores the board data
        # NOTE: takes ~0.02ms for length 5,
        # and it scales with higher number of history
        self.board_history = deque[list[Unit]]([], maxlen=30)

        # stores the hash of screen in last 2 frames
        # it is used to detect if screen is changing
        self.screen_hash_queue = deque[str]([], maxlen=2)
        self.screen_hash_last_changed = time.time()

        # it is used to detect game end
        # if game end then, this value is [False, True]
        self.end_game_queue = deque[bool]([], maxlen=2)

        # used to detect window type change
        self.window_type_queue = deque(["", ""], maxlen=2)
        self.ad_start = -1

        # detects when bad luck is changed, used to properly
        # log when bad luck started and ended
        self.is_bad_luck_queue = deque([False, False], maxlen=2)

        # logger setup
        worker_id = str(self.config.worker)
        file_handler = create_file_handler(worker_id)
        root.addHandler(file_handler)
        self.is_restart_required: bool = False

    def bot_tick(self, img: MatLike):
        display_img = img.copy()
        web = self.web
        config = self.config
        storage = self.storage
        session = self.session
        manager = self.manager
        ocr = self.ocr
        texts: list[Text]

        if config.force_restart_browser:
            raise BrowserRestartRequired

        self.screen_hash_queue.append(get_img_hash(img))
        is_frozen = (
            len(self.screen_hash_queue) == 2
            and self.screen_hash_queue[0] == self.screen_hash_queue[1]
        )
        # frozen screen detection
        # exception in line 437
        if not is_frozen:
            self.screen_hash_last_changed = time.time()
        frozen_duration = time.time() - self.screen_hash_last_changed
        remaining = int(60 - frozen_duration)
        remaining = max(0, remaining)

        in_game = get_is_in_game(img) or get_is_mana_bottle(img)
        if not in_game:
            window_type = get_window_type_web(web)
            self.window_type_queue.append(window_type)
            if (
                len(self.window_type_queue) == 2
                and self.window_type_queue[0] != self.window_type_queue[1]
            ):
                if self.window_type_queue[1] == "ad":
                    self.ad_start = time.time()
                    logger.info("Ads has started.")
                if self.window_type_queue[0] == "ad":
                    logger.info("Ads has ended.")
                    storage.save()

            if window_type != "ad" and remaining <= 50:
                logger.negative(f"Frozen screen. Restarting in {remaining}...")
                if remaining <= 0:
                    self.restart_browser()

            if window_type == "ad":
                start = time.time()
                limit = 90
                elapsed = (start - self.ad_start) if self.ad_start >= 0 else 0
                remaining = max(0, int(limit - elapsed))
                logger.info(f"Ad Detected..., remaining = {remaining}")
                vision_time_taken = time.time() - start
                if remaining <= 0:
                    logger.info("Forcibly closing ads...")
                    web.kill_ads()
                    self.ad_start = time.time()
                    storage.disable_ads_until = (
                        time.time() + 2 * 60
                    )  # disable ads for next 2 minutes
                    storage.save()
                    return
                return

        if in_game:
            start = time.time()
            if remaining <= 50:
                logger.negative(f"Frozen screen. Restarting in {remaining}...")
                if remaining <= 0:
                    self.restart_browser()

            mana, mana_btn = get_mana_info(img, ocr)
            state = VisionState(
                img=img,
                mana=mana,
                mana_btn=mana_btn,
                hero_spell=get_hero_spell(img),
                unit_mana_levels=get_unit_mana_level(img, ocr),
                modifiers_blocked=get_is_modifiers_blocked(img),
                is_bad_luck=get_is_bad_luck(img),
                wave=get_wave(img),
                ally_chat=get_ally_chat(img),
                is_positive_modifier_select=get_is_positive_modifier_select(img),
                is_quick_chat_open=get_is_quickchat_open(img),
            )
            action_args = ActionArgs(
                web,
                config,
                state,
                session,
                storage,
                manager,
            )
            state.all_units = get_all_units(img, state.get_unit_choices())
            self.board_history.append(state.all_units)
            state.all_units = fix_board_by_history(self.board_history)

            state.merges = get_merges(state.all_units)
            self.is_bad_luck_queue.append(state.is_bad_luck)
            chain = get_connected_units(state.all_units, ["engineer", "portal_keeper"])
            self.end_game_queue.append(False)

            draw_unit_mana_level(display_img, state.unit_mana_levels)
            draw_mana_info(display_img, (mana, mana_btn))
            draw_units(display_img, state.all_units)
            draw_hero_spell(display_img, state.hero_spell)
            draw_connected_units(display_img, chain)
            draw_wave(display_img, state.wave)

            vision_time_taken = time.time() - start
            self.signals.display_img.emit(display_img)
            self.signals.vision_time.emit(vision_time_taken)

            if list(self.is_bad_luck_queue) == [False, True]:
                logger.negative("Bad luck modifier detected.")
                logger.negative("Merging disabled.")
            if list(self.is_bad_luck_queue) == [True, False]:
                logger.info("Bad luck modifier not detected.")
                logger.info("Merging is re-enabled.")

            if update_unit_merge(action_args):
                return

            if close_quick_chat(action_args):
                return

            handle_in_game(action_args)
            return

        # tutorial
        # we know that tutorial has visible heart, but no chat icon
        # chat icon condition is already handled above (in_game)
        # so, we know that we are in tutorial if heart icon exists
        is_tutorial = get_is_heart(img)
        if is_tutorial:
            start = time.time()
            unit_choices = [
                "archer",
                "poisoner",
                "fire_mage",
                "lightning_mage",
                "cold_mage",
            ]

            mana, mana_btn = get_mana_info(img, ocr)

            state = VisionState(
                img=img,
                mana=mana,
                mana_btn=mana_btn,
                tutorial_hand=get_tutorial_hand(img),
                all_units=get_all_units(img, unit_choices),
                is_tutorial_msg=get_is_tutorial_msg(img),
                is_positive_modifier_select=get_is_positive_modifier_select(img),
            )
            action_args = ActionArgs(
                web,
                config,
                state,
                session,
                storage,
                manager,
            )
            non_empty_units = [u for u in state.all_units if u.value != "empty"]

            if mana_btn.is_ready or len(non_empty_units) != 2:
                # don't merge when mana btn available or
                # number of units is not exactly 2
                # to avoid getting stuck
                merges = []
            else:
                merges = get_merges(state.all_units)
                # always merge right to left and down to top to avoid getting stuck
                merges.sort(key=lambda p: p[0].rect[1], reverse=True)
                merges.sort(key=lambda p: p[0].rect[0], reverse=True)
            state.merges = merges

            draw_text_with_background(display_img, "Tutorials", (0, 0))
            draw_tutorial_hand(display_img, state.tutorial_hand)
            draw_units(display_img, state.all_units)
            draw_mana_info(display_img, (mana, mana_btn))
            draw_merges(display_img, merges[:1])
            vision_time_taken = time.time() - start
            self.signals.display_img.emit(display_img)
            self.signals.vision_time.emit(vision_time_taken)
            handle_tutorial(action_args)
            return

        # main navigation
        start = time.time()

        # vision
        texts, debug_img = get_texts_in_screen(img)

        clan = [text for text in texts if text.value == "Clan"]
        # if clan screen is screen screen_has_last_changed is updated
        # causing frozen issue to not happen
        if config.mode == Mode.PVE_HELP and clan:
            self.screen_hash_last_changed = time.time()

        state = VisionState(
            img=img,
            nav=get_nav(img),
            texts=texts,
            gold=get_gold(img, ocr),
            close_buttons=get_close_button(img),
            down_arrows=get_dungeon_down_arrows(img),
            ads=get_ads(img),
            is_tutorial_msg=get_is_tutorial_msg(img),
            tutorial_hand=get_tutorial_hand(img),
            is_blue_screen=get_is_blue_screen(img),
            terms_accept=get_terms_accept(img),
            is_positive_modifier_select=get_is_positive_modifier_select(img),
            is_magic_dust_exchange=get_is_magic_dust_exchange(img),
            open_expedition_screen=get_expedition_notif_badges(img),
            add_expedition_hero=get_add_expedition_hero(img),
            knowledge_base_notifs=get_knowledge_base_notifs_badge(img),
            community_notifs=get_community_notifs_badge(img),
            new_knowledge=get_new_knowledge(img),
            more_knowledge=get_more_knowledge(img),
            settings_notifs=get_settings_notifs_badge(img),
            is_clan_chatbox_open=get_is_clanchat_open(img),
            is_talent_ascend_complete=get_is_talent_ascend_complete(img),
            is_starry_reward=get_is_starry_reward(img),
            is_hero_ability_avail=get_is_hero_ability_avail(img),
            is_new_ability_avail=get_is_new_ability_avail(img),
            is_hero_upgraded=get_is_hero_upgraded(img),
            first_hero=get_first_hero(img),
            is_exp_tutorial=get_is_tutorial_expedition(img),
            is_next_card_button=get_is_next_card_button(img),
            is_legalinfo_screen=get_is_legalinfo_screen(img),
            is_currencies_screen_open=get_is_currencies_screen(img),
            exp_hero=get_first_exp_hero(img),
            cards_count=get_card_count(img, ocr),
            is_dragon_rift=get_is_dragon_rift(img),
            is_wing_avail=get_is_wing_avail(img),
            rift_level=get_rift_level(img),
            birthday_rewards=get_birthday_rewards(img),
            is_daily_rewards_frozen=get_is_daily_rewards_frozen(img),
            is_festive_store=get_is_festive_store(img),
        )
        action_args = ActionArgs(
            web,
            config,
            state,
            session,
            storage,
            manager,
        )

        if self.session.play_until - time.time() < 0:
            logger.info(f"Play time for {session.email} complete.")
            if not in_game:
                web.close()
                reset_session(session)
                reset_storage(storage)
                return

        self.end_game_queue.append(state.get_is_eog_1())
        if list(self.end_game_queue) == [False, True]:
            state.is_eog_start = True
            if config.stop_after_game_ends:
                logger.info("Game end detected, stopping bot...")
                self.signals.stop.emit()
            unit_cache.clear()  # when game ends, deck can change
            self.board_history.clear()
            self.end_game_queue.clear()

        if state.get_is_help_modal():
            maps = get_selected_clan_treasure_maps(img)
            state.selected_clan_treasure_maps = maps
            maps = get_available_clan_treasure_maps(img)
            state.available_clan_treasure_maps = maps

        if (
            state.get_is_store_screen()
            or state.get_is_card_screen()
            or state.get_is_home_screen()
        ):
            state.crystals = get_crystals(img, ocr)
            state.magic_dust = get_magic_dust(img, ocr)

        if state.get_is_mail_modal():
            state.mail_badges = get_mail_notif_badges(img)

        if state.get_is_eog_1():
            state.eog_trophy = get_eog_trophy(img, ocr)
            state.eog_winrate = get_eog_winrate(img, ocr)

        if state.get_is_eog_damage_screen():
            state.eog_crit = get_eog_crit(img, ocr)

        if state.get_is_text("Confirming purchase"):
            state.collect_buttons = get_buttons(img)

        if state.get_is_modal():
            state.collect_buttons = get_buttons(img)
            state.is_crystal = get_is_crystal(img)

        if state.get_is_home_screen():
            state.quest_badges = get_quest_notif_badges(img)
            state.mail_notifs = get_mail_notifs(img)
            state.menu_notifs = get_menu_notifs_badge(img)
            state.is_sp_reward_available = get_is_sp_reward(img)
            state.is_league_notif = get_league_notif_badge(img)
            state.is_birthday_notif = get_is_birthday_notif(img)
            session.player_id = get_player_id(img)

        if state.is_currencies_screen_open:
            session.magic_bells = get_magic_bells(img, ocr)
            session.rune_keys = get_currencies(img, "rune_key", ocr)
            session.essence = get_currencies(img, "essence", ocr)
            session.clan_coins = get_currencies(img, "clan_coin", ocr)
            session.faction_cores = get_faction_cores(img, ocr)
            _, buffer = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 20])
            session.screenshot = base64.b64encode(buffer.tobytes()).decode()

        if state.get_is_store_screen():
            state.store_cards = get_store_cards(img, ocr)
            state.is_store_workshop_active = get_is_store_workshop_active(img)
            state.is_store_primary_active = get_is_store_primary_active(img)
            state.is_store_sales_active = get_is_store_sales_active(img)

        if state.get_is_card_screen():
            state.division_notification = get_is_division_reward(img)
            state.legendary_summ = get_legendary_summ(img)
            state.deck = get_deck(img)
            state.selected_cards = get_cards(img, selected=True)
            state.selected_heroes = get_cards(img, selected=True, heroes=True)
            state.is_perks_active = get_is_perks_active(img)

        if state.get_is_knowledge_base():
            state.right_arrows = get_right_arrows(img)

        if state.get_is_text("Selecting allies"):
            state.available_tresure_maps = get_available_treasure_maps(img)
            state.selected_tresure_maps = get_selected_treasure_maps(img)

        if state.get_is_expedition_screen() or state.is_tutorial_msg:
            state.expedition = get_expedition(img)

        if state.get_is_quests_screen():
            state.quest_notif = get_individual_quest_notif_badge(img)
            state.super_quest = get_is_super_quest(img)

        if state.get_is_festive_screen():
            state.is_festive_spin_notif1 = get_is_festive_spin_notif1(img)
            state.is_festive_spin_notif2 = get_is_festive_spin_notif2(img)
            state.is_festive_collection_avail = get_is_festive_collection_avail(img)

        if state.is_festive_store:
            state.talent_coins = get_talent_coins(img, ocr)

        if state.get_is_clan_screen():
            state.clan_all_rewards = get_clan_all_rwds(img)

        if state.get_is_festive_carousal():
            state.is_festive_spin_avail = get_is_festive_spin_avail(img)
            state.is_more_chips_notif = get_is_more_chips_notif(img)

        if state.is_tutorial_msg:
            state.rift_spell_select = get_rift_spell_select(img)
            state.open_rift_spells = get_rift_open_spell(img)
            state.faction_tutorial = get_faction_tutorial(img)

        # visualization
        if config.debug_ocr:
            display_img = debug_img
            display_img = cv2.cvtColor(display_img, cv2.COLOR_GRAY2BGR)
            draw_texts(display_img, texts)
        else:
            draw_tutorial_hand(display_img, state.tutorial_hand)
            draw_objects(display_img, state.quest_badges, "quest_badge")
            draw_objects(display_img, state.close_buttons, "close")
            draw_objects(display_img, state.ads, "ad_button")
            draw_objects(display_img, state.down_arrows, "down_arrow")
            draw_objects(display_img, state.right_arrows, "right_arrow")
            draw_cards(display_img, state.selected_cards)
            draw_nav(display_img, state.nav)
            draw_store_cards(display_img, state.store_cards)

        vision_time_taken = time.time() - start

        # send signals to app
        if state.eog_trophy >= 0:
            self.signals.eog_trophy.emit(state.eog_trophy)
        self.signals.display_img.emit(display_img)
        self.signals.vision_time.emit(vision_time_taken)

        # Change game mode based on treasure map availability
        if config.mode == Mode.CRIT_FARM:
            if not session.has_treasure_maps:
                if config.game_mode != "pvp":
                    logger.info("No more treasure maps, switching to PvP mode...")
                    self.signals.game_mode_changed.emit("pvp", True, "", "")

        # actions
        # the action functions return True if an action is performed
        if config.disable_actions:
            return

        # TODO: deprecate function args that do not start with (config, state)
        # NOTE: the order of the args MUST be
        # config, state, storage, session, manager
        if handle_loading_screen(action_args):
            return
        if handle_festival_of_talents(action_args):
            return
        if handle_community_rewards(action_args):
            return
        if handle_knowledge_base(action_args):
            return
        if handle_quests_screen(action_args):
            return
        if handle_mail(action_args):
            return
        if handle_expedition(action_args):
            return
        if handle_watch_ads(action_args):
            return
        if handle_daily_rewards_screen(action_args):
            return
        if handle_birthday_rewards(action_args):
            return
        if handle_trophy_rewards(action_args):
            return
        if handle_pass_reward_screen(action_args):
            return
        if handle_faction_core_selection(action_args):
            return
        if handle_eog_screen(action_args):
            return
        if handle_eog_damage_screen(action_args):
            return
        if handle_clan_screen(action_args):
            return
        if handle_store_sales(action_args):
            return
        if handle_store_workshop(action_args):
            return
        if handle_store_primary(action_args):
            return
        if handle_events_screen(action_args):
            return
        if handle_dungeon_screen(action_args):
            return
        if handle_home_screen(
            action_args, self.on_cards_navigate, self.on_store_navigate
        ):
            return
        if handle_hero_tavern_screen(action_args):
            return
        if handle_terms(action_args):
            return
        if handle_card_screen(action_args):
            return
        if handle_legendary_summ_screen(action_args):
            return
        if handle_division_screen(action_args):
            return
        if handle_legalinfo_screen(action_args):
            return
        if handle_perks(action_args):
            return

        # card screen is divided into multiple functions
        # because of it's complexity
        if handle_scan_cards(action_args):
            return
        if config.mode == Mode.CRIT_FARM:
            if handle_build_deck(action_args, self.on_deck_change):
                return
        if handle_heroes(action_args):
            return
        if state.get_is_card_screen():
            storage.last_card_check = time.time()
            storage.save()
            nav_rect = state.get_nav_rect("battle")
            if nav_rect:
                # return to home screen
                click_on_rect(web.ws, nav_rect)
            return
        if handle_dragon_rift(action_args):
            return
        # important this needs to be at last to avoid interfering with other
        # functions
        if handle_overlay_screen(action_args):
            return
        # these needs to be at last, as tutorial hand is messing up with other funcitons
        #  and tutorial messages must be handled after tutorial pointer, as tutorial hand may also cotain message
        if handle_tutorial_hand(
            action_args
        ):  # keep it before  handle_tutorial_msg, as tutorial hand may also cotain message
            return
        if handle_tutorial_msg(action_args):
            return

    @expo_backoff(
        [
            WindowNotFoundError,
            ChromeLegacyWindowNotFoundError,
            LoginError,
            BadResolutionError,
            WebSocketTimeoutException,
            WebSocketConnectionClosedException,
            BrowserRestartRequired,
            PlaywrightError,
            psutil.NoSuchProcess,
        ]
    )
    def restart_browser(self):
        logger.info("Initiating browser restart...")
        self.config.force_restart_browser = False
        self.web.close()
        initiate_game_startup_sequence(
            self.session,
            self.signals,
            self.config,
            self.manager,
            self.storage,
            self.web,
        )
        self.screen_hash_last_changed = time.time()
        self.screen_hash_queue.clear()
        return

    def on_store_navigate(self):
        self.storage.last_store_check = time.time()
        self.storage.save()
        self.session.store_scroll_direction = "down"
        self.session.store_daily_offer = False
        self.session.store_daily_offer_refresh = False
        self.session.store_rhandom_roulette = False
        self.session.ever_winning_roulette = False

    def on_cards_navigate(self):
        # rescan cards and heroes
        self.session.cards.clear()
        self.session.heroes.clear()
        self.session.scan_complete = False
        DECK_BUILT_EVENT.clear()
        self.session.scan_heroes = True
        self.session.talents_selected = False
        self.session.legendary_cards_count = 0

    def on_deck_change(self, deck: list[Card], best_deck: list[CardPreset]):
        best_deck_mapping = {c.name: c for c in best_deck}
        data = [best_deck_mapping[c.unit_name] for c in deck]
        self.signals.deck_changed.emit(data)

    def run(self):
        self.web = Web(self.config, self.session)
        try:
            # intialization (runs one time)
            logger.info("Parsing config and account data from manager...")
            server = self.manager.get_or_create_server(self.session.server)
            self.session.server_id = server["id"] or -1
            worker_name, server_id = (
                self.session.worker,
                self.session.server_id,
            )
            with ThreadPoolExecutor() as e:
                future1 = e.submit(self.manager.get_app_settings)
                future2 = e.submit(
                    self.manager.get_or_create_worker, worker_name, server_id
                )
                _, settings = future1.result()
                worker_obj = future2.result()

            self.session.screenshot_ssh_host = settings["screenshot_ssh_host"] or ""
            self.session.screenshot_ssh_user = settings["screenshot_ssh_user"] or ""
            self.session.screenshot_ssh_pass = settings["screenshot_ssh_pass"] or ""
            self.session.two_captcha_key = settings["two_captcha_key"] or ""
            self.signals.sentry_dsn_changed.emit(settings["sentry_dsn"] or "")
            self.session.worker1 = worker_obj
            self.session.worker_id = worker_obj["id"] or -1

            try:
                initiate_game_startup_sequence(
                    self.session,
                    self.signals,
                    self.config,
                    self.manager,
                    self.storage,
                    self.web,
                )
            except (
                WindowNotFoundError,
                ChromeLegacyWindowNotFoundError,
                LoginError,
                BadResolutionError,
                WebSocketTimeoutException,
                WebSocketConnectionClosedException,
                BrowserRestartRequired,
                PlaywrightError,
                psutil.NoSuchProcess,
            ) as e:
                logger.error(f"Error: {e}")
                self.restart_browser()
            except Exception as e:
                logger.error("Error: {e}")
                raise e
            self.screen_hash_last_changed = time.time()
            while True:
                try:
                    if self.is_restart_required:
                        self.restart_browser()
                        self.is_restart_required = False
                    pause()
                    img = get_web_img(f"{self.config.title} - Brave")
                    self.bot_tick(img)
                    if self.session.account_id == -1:
                        initiate_game_startup_sequence(
                            self.session,
                            self.signals,
                            self.config,
                            self.manager,
                            self.storage,
                            self.web,
                        )
                except (TemplateNotFound, NoMatchingTemplateError) as e:
                    logger.error(f"Bot has missing assets: {e}")
                except (
                    WindowNotFoundError,
                    ChromeLegacyWindowNotFoundError,
                    LoginError,
                    BadResolutionError,
                    WebSocketTimeoutException,
                    WebSocketConnectionClosedException,
                    BrowserRestartRequired,
                    PlaywrightError,
                    psutil.NoSuchProcess,
                ) as e:
                    logger.error(f"Error: {e}")
                    self.restart_browser()

                wait(1)
        except Exception as e:
            self.signals.exception.emit(e)
