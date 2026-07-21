"""
In this project we use four types of data state,

BotConfig: Stores the configuration of the bot
that can be changed via GUI and is stored in file

LocalStorage: Stores persistent data that is not configuration in file

Session: Stores data that is not required to be persistent,
this data is cleared after bot is closed

VisionState: Stores the data that is extracted from reading the image
from the screen
"""

import json
import re
import time
from collections import deque
from enum import Enum
from typing import Literal, Optional

from cv2.typing import MatLike
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from PyQt6.QtCore import QObject, pyqtSignal

from rr.constants import BOT_CONF_DIR
from rr.rr_manager.helper import Manager
from rr.rr_manager.responses import AccountSchema, WorkerSchema
from rr.utils.collections import teque, tfloat
from rr.vision.types import (
    Card,
    FactionCores,
    HeroSpell,
    Mana,
    ManaButton,
    NavItem,
    NavItemChoices,
    Rect,
    StoreCard,
    Text,
    Unit,
    UnitManaLevel,
    Wave,
)


class Mode(Enum):
    MANUAL = "manual"
    PVE_HELP = "pve_help"
    CRIT_FARM = "crit_farm"


class AllyMessage(Enum):
    HELP = "help"
    THANKS = "thanks"


class RateMonitor(BaseModel):
    data: deque[float] = Field(
        default_factory=lambda: deque([], maxlen=1024), exclude=True
    )

    def add(self):
        self.data.appendleft(time.time())

    def count(self, interval: float):
        """
        Counts the number of timestamps in the
        last interval seconds
        """
        count = 0
        for i in self.data:
            if time.time() - i > interval:
                break
            count += 1
        return count

    def exceeds(self, threshold: int, interval: float):
        self.add()
        if self.count(interval) > threshold:
            self.data.clear()
            return True
        return False


class BotConfig(BaseModel):
    start: bool = True
    worker: str = ""
    mode: Mode = Mode.CRIT_FARM
    game_mode: Literal["pve", "pvp"] = "pvp"
    pve_mode: Literal["solo", "duo"] = "solo"
    clan: str = ""
    dungeon_floor: int = 7  # 0 = latest floor ,
    # make 7th floor default instead of latest floor as bot cannot easily clear higher floors
    hero_logic: int = 0
    disable_store: bool = False
    disable_ads: bool = False
    disable_rewards: bool = False
    disable_analytics: bool = False
    disable_actions: bool = False
    stop_after_game_ends: bool = False
    pve_booster: bool = False
    use_treasure_map: bool = True
    upgrade_cards: bool = True
    ascend_talents: bool = True
    debug_ocr: bool = False
    reserve_gold: int = 0
    title: str = "Rush Royale - Brave"
    instance: str = "Nougat64"
    level_up: tuple[bool, bool, bool, bool, bool] = (
        True,
        True,
        True,
        True,
        False,
    )
    ideal_count: tuple[int, int, int, int, int] = (
        15,
        15,
        2,
        2,
        0,
    )
    port: int = -1
    force_restart_browser: bool = True

    def save(self):
        with open(BOT_CONF_DIR / f"worker{self.worker}_config.json", "w") as f:
            f.write(self.model_dump_json(indent=2))

    def get_is_join_clan(self):
        return self.mode == Mode.CRIT_FARM and self.clan

    def get_is_pve_booster(self):
        return self.game_mode == "pve" and self.pve_booster

    def get_ideal_count(self, unit_choices: list[str]) -> dict[str, int]:
        """Get ideal count including non deck units like magic_drum with count 0"""
        # filter out magic_drum from unit_choices to avoid index issues
        original_choices = [
            u for u in unit_choices if u not in ("magic_drum", "ice", "gift")
        ]
        ideal_count = {u: self.ideal_count[i] for i, u in enumerate(original_choices)}
        ideal_count["magic_drum"] = 0
        ideal_count["gift"] = 0
        ideal_count["ice"] = 15
        return ideal_count

    def get_level_up_unit(self, unit_choices: list[str]) -> list[str]:
        """Get unit names that should be leveled up, excluding non deck cards like magic_drum"""
        # filter out magic_drum from unit_choices to avoid index issues
        original_choices = [
            u for u in unit_choices if u not in ("magic_drum", "ice", "gift")
        ]
        level_up_units = []
        for i, unit_name in enumerate(original_choices):
            if i < len(self.level_up) and self.level_up[i]:
                level_up_units.append(unit_name)
        return level_up_units

    @classmethod
    def load(cls, worker: str):
        try:
            with open(BOT_CONF_DIR / f"worker{worker}_config.json") as f:
                data = json.load(f)
                data["worker"] = worker
                return cls(**data)
        except (FileNotFoundError, ValidationError, json.JSONDecodeError):
            return cls(worker=worker)


class LocalStorage(BaseModel):
    worker: str = ""
    cdp_port: int = -1
    last_store_check: float = -1
    last_card_check: float = -1
    last_event_check: float = -1
    last_mail_check: float = -1
    last_quest_check: float = -1
    last_watch_ads: float = -1
    last_home_analytics: float = -1
    last_online_analytics: float = -1
    disable_ads_until: float = 0
    login_attempts: int = 0
    shaman_merges: int = 0
    last_free_exp_reward: float = -1
    last_menu_check: float = -1
    last_health_check: float = -1
    current_deck: list[Card] = []
    last_currencies_check: float = -1
    card_scanned_account_id: int = -1
    last_festival_check: float = -1
    last_festival_store_check: float = -1
    last_leg_summ_check: float = -1
    last_league_rwd_check: float = -1
    last_clan_check: float = -1
    last_dr_rift_check: float = 1
    last_btday_check: float = -1

    def ads_disabled(self) -> bool:
        """returns True if ads are currently disabled (until disable_ads_until)."""
        return time.time() < getattr(self, "disable_ads_until", 0)

    def save(self):
        data = self.model_dump()
        with open(BOT_CONF_DIR / f"worker{self.worker}_local_storage.json", "w") as f:
            json.dump(data, f, indent=2)

    @classmethod
    def load(cls, worker: str):
        try:
            with open(BOT_CONF_DIR / f"worker{worker}_local_storage.json") as f:
                data = json.load(f)
                data["worker"] = worker
                return cls(**data)
        except (FileNotFoundError, ValidationError, json.JSONDecodeError):
            return cls(worker=worker)


class Session(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    prod: bool = True
    arrange_window: bool = True
    server: str = ""
    worker: str = ""
    worker_id: int = -1
    account_id: int = -1
    email: str = ""
    password: str = ""
    screenshot_ssh_host: str = ""
    screenshot_ssh_user: str = ""
    screenshot_ssh_pass: str = ""
    two_captcha_key: str = ""
    store_scroll_direction: str = "down"
    deck_build_last_tried_card: str | None = None
    play_until: float = -1.0
    has_treasure_maps: bool = True
    cards: list[Card] = []
    heroes: set[Card] = set()
    current_deck: list[Card] = []
    scan_deck: bool = False
    scan_complete: bool = False
    scan_heroes: bool = False
    talents_selected: bool = False
    ascend_talent: bool = False
    trophies: int = 0
    crit: int = 0
    legendary_cards_count: int = 0
    exchange_magic_dust: bool = False
    quest_selected: bool = False
    scroll_up: bool = False
    last_text: list[Text] = []
    last_bells_collected: float = -1
    festive_store: bool = False
    festive_store_scroll_up: bool = False
    festive_store_last_text: list[Text] = []
    # assigning dummy account initially to avoid issues with pre-commit
    # this will also not cause any issue as account field is not used
    # until it is fetched from manager
    manager: Manager = Manager()
    account: AccountSchema = AccountSchema(
        id=-1,
        email="",
        password="",
        ip_address=None,
        country=None,
        assigned_server=None,
        assigned_worker=None,
        date_server_assigned=None,
        date_worker_assigned=None,
        play_duration="",
        winrate=0.0,
        gold=0,
        crystals=0,
        trophies=0,
        magic_dust=0,
        crit=0,
        magic_bells=0,
        rune_keys=0,
        essence=0,
        fa_cores=0,
        mc_cores=0,
        ts_cores=0,
        kl_cores=0,
        dd_cores=0,
        clan_coins=0,
        season_pass_level=None,
        perk_frgmnt=0,
        date_last_played=None,
        clan=None,
        date_last_store_bells_collected=None,
        legendary_card_count=0,
        not_for_sale=False,
        is_purchased=False,
        date_purchased=None,
        is_completed=False,
        date_completed=None,
        is_g2g_offer_created=False,
        date_g2g_offer_created=None,
        is_disabled=False,
        date_disabled=None,
        disabled_by=None,
        disabled_reason=None,
        date_modified="",
        date_created="",
        export_metrics=False,
        account_id=None,
        screenshot=None,
    )
    worker1: WorkerSchema = WorkerSchema(
        id=-1,
        name="",
        server=-1,
        date_modified="",
        date_created="",
    )
    server_id: int = -1

    season_pass_level: int = -1
    # sp reward refers to season pass
    magic_bells: int = -1
    rune_keys: int = -1
    essence: int = -1
    faction_cores: FactionCores = FactionCores()
    clan_coins: int = -1
    experiment_coins: int = -1
    page_of_secrets: int = -1
    trading_tokens: int = -1
    legendary_fragments: int = -1
    perk_frgmnt: int = -1
    player_id: str = ""
    screenshot: str = ""

    # flag to store if store tasks have been completed
    store_daily_offer: bool = False
    store_daily_offer_refresh: bool = False
    store_rhandom_roulette: bool = False
    ever_winning_roulette: bool = False

    # timers
    name_change_attempts: teque = teque(maxlen=50)
    blue_screen_seen: teque = teque(maxlen=50)

    # rate monitors
    rm_loading: RateMonitor = RateMonitor()
    rm_eog: RateMonitor = RateMonitor()
    rm_daily_rewards: RateMonitor = RateMonitor()
    rm_eog_damage: RateMonitor = RateMonitor()

    last_card_upgrade: dict[str, tfloat] = {}
    is_talent_ascend_mode: bool = False
    pve_helper_merge_enabled: bool = False

    # this is set to True on end of game start
    # then after a delay using rate monitor, anlaytics is
    # sent to manager and this is set to False
    # the delay is required because there is an animation
    # and the stats needs some time to render properly
    is_send_analytics_queued_eog: bool = False
    is_send_analytics_queued_eog_dmg: bool = False

    def get_is_store_tasks_complete(self, disable_ads: bool = False):
        return (
            (self.store_rhandom_roulette or disable_ads)
            and self.store_daily_offer
            and (self.store_daily_offer_refresh or disable_ads)
            and (self.ever_winning_roulette or disable_ads)
        )

    def get_window_placement(self):
        if not self.arrange_window:
            return 0  # do not arrange
        return int(self.worker) if self.worker.isdigit() else 1


class VisionState(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    img: MatLike
    nav: list[NavItem] = []
    texts: list[Text] = []
    cards: list[Card] = []
    selected_cards: list[Card] = []
    selected_heroes: list[Card] = []
    deck: list[Card] = []
    ads: list[tuple[Rect, float]] = []
    crystals: int = 0
    gold: int = 0
    magic_dust: int = 0
    eog_trophy: int = 0
    eog_crit: int = 0
    eog_winrate: int = 0
    quest_badges: list[tuple[Rect, float]] = []
    store_badges: list[tuple[Rect, float]] = []
    chest_badges: list[tuple[Rect, float]] = []
    division_notification: bool = False
    # mail notifs and badges can be confusing
    # notifs is notification on hamburger menu
    # and badges is mail badges on modal
    mail_notifs: list[tuple[Rect, float]] = []
    mail_badges: list[tuple[Rect, float]] = []
    close_buttons: list[tuple[Rect, float]] = []
    collect_buttons: list[tuple[Rect, float]] = []
    available_tresure_maps: list[tuple[Rect, float]] = []
    selected_tresure_maps: list[tuple[Rect, float]] = []
    available_clan_treasure_maps: list[tuple[Rect, float]] = []
    selected_clan_treasure_maps: list[tuple[Rect, float]] = []
    down_arrows: list[tuple[Rect, float]] = []
    right_arrows: list[tuple[Rect, float]] = []
    is_tutorial_msg: bool = False
    is_eog_start: bool = False
    is_magic_dust_exchange: bool = False
    is_store_workshop_active: bool = False
    store_cards: list[StoreCard] = []
    tutorial_hand: Rect | None = None
    is_blue_screen: bool = False
    terms_accept: Rect | None = None
    faction_tutorial: Rect | None = None
    open_expedition_screen: list[tuple[Rect, float]] = []
    add_expedition_hero: list[tuple[Rect, float]] = []
    menu_notifs: list[tuple[Rect, float]] = []
    knowledge_base_notifs: list[tuple[Rect, float]] = []
    community_notifs: list[tuple[Rect, float]] = []
    new_knowledge: list[tuple[Rect, float]] = []
    more_knowledge: list[tuple[Rect, float]] = []
    settings_notifs: bool = False
    is_talent_ascend_complete: bool = False
    is_starry_reward: bool = False
    is_hero_ability_avail: bool = False
    is_new_ability_avail: Rect | None = None
    is_hero_upgraded: bool = False
    first_hero: Rect | None = None
    is_exp_tutorial: bool = False
    is_next_card_button: bool = False
    legendary_summ: bool = False
    is_legalinfo_screen: bool = False
    is_more_chips_notif: bool = False
    is_festive_spin_notif1: bool = False
    is_festive_spin_notif2: bool = False
    exp_hero: Rect | None = None
    cards_count: int = 0
    expedition: list[tuple[Rect, float]] = []
    quest_notif: list[tuple[Rect, float]] = []
    talent_coins: int = 0
    is_festive_collection_avail: bool = False
    is_clan_chatbox_open: bool = False
    is_sp_reward_available: bool = False
    is_currencies_screen_open: bool = False
    is_league_notif: bool = False
    super_quest: bool = False
    clan_all_rewards: bool = False
    is_dragon_rift: bool = False
    is_wing_avail: bool = False
    rift_level: list[tuple[Rect, float]] | None = []
    rift_spell_select: bool = False
    open_rift_spells: bool = False
    is_birthday_notif: bool = False
    birthday_rewards: list[tuple[Rect, float]] | None = []
    is_festive_spin_avail: bool = False
    is_store_primary_active: bool = False
    is_store_sales_active: bool = False
    is_perks_active: bool = False
    is_daily_rewards_frozen: bool = False
    is_crystal: bool = False
    # in game states
    mana: Mana = Mana()
    mana_btn: ManaButton = ManaButton()
    hero_spell: HeroSpell | None = None
    # stores only last known board
    # if a tile has a visible unit it stores that
    # if a tile is blocked then it stores the last unit
    # which was there
    all_units: list[Unit] = []
    unit_mana_levels: list[UnitManaLevel] = []
    modifiers_blocked: bool = False
    merges: list[tuple[Unit, Unit]] = []
    is_bad_luck: bool = False
    wave: Wave = Wave()
    is_positive_modifier_select: bool = False
    ally_chat: Optional[AllyMessage] = None
    is_quick_chat_open: bool = False
    is_festive_store: bool = False

    # NOTE: if the data can be derived from attributes of VisionState
    # it must be implemented as a method
    # data must always have a single source of truth
    # we can take dob and age as an example
    def get_unit_choices(self):
        units = [u.unit_name for u in self.unit_mana_levels if u.unit_name != "unknown"]
        if "magic_drum" not in units:
            units.append("magic_drum")
        if "ice" not in units:
            units.append("ice")
        if "gift" not in units:
            units.append("gift")
        return units

    def get_selected_nav(self):
        return [n for n in self.nav if n.selected]

    def get_is_home_screen(self):
        return [n for n in self.get_selected_nav() if n.name == "battle"] != []

    def get_is_store_screen(self):
        return [n for n in self.get_selected_nav() if n.name == "store"] != []

    def get_is_card_screen(self):
        return [n for n in self.get_selected_nav() if n.name == "cards"] != []

    def get_is_clan_screen(self):
        return [n for n in self.get_selected_nav() if n.name == "clan"] != []

    def get_is_event_screen(self):
        return [n for n in self.get_selected_nav() if n.name == "event"] != []

    def get_is_text(self, text: str):
        return [t for t in self.texts if re.fullmatch(text, t.value)] != []

    def get_is_modal(self):
        return self.close_buttons != []

    def get_is_knowledge_base(self):
        return [t for t in self.texts if t.value in ["Collect reward", "Got it"]]

    def get_nav_rect(self, name: NavItemChoices):
        nav = [n.rect for n in self.nav if n.name == name]
        if nav:
            return nav[0]
        return None

    def get_is_card_screen_bot(self):
        locked_cards = [c for c in self.cards if c.is_locked]
        cards_not_found = [c for c in self.texts if c.value == "Cards not found"]
        return locked_cards or cards_not_found

    def get_is_card_screen_top(self):
        return self.deck != []

    def get_is_eog_1(self):
        # eog_1 means end of game first screen
        # both PVP and PVE have same eog screen
        pvp_pve = (
            self.get_is_text("DEFEAT") or self.get_is_text("VICTORY")
        ) and not self.get_is_text("Reward")
        return pvp_pve

    def get_is_eog_damage_screen(self):
        damage = any(re.fullmatch(r"Damage de.lt", t.value) for t in self.texts)
        cont = any(re.search(r"C.{1,2}ntinu.", t.value) for t in self.texts)
        return damage and cont

    def get_is_victory(self):
        # scan the texts bot to top, the first text to match victory or
        # defeat determines is_victory
        texts = sorted(self.texts, key=lambda t: t.rect[1], reverse=True)
        for t in texts:
            if t.value == "VICTORY":
                return True
            if t.value == "DEFEAT":
                return False
        return False

    def get_is_mail_modal(self):
        return self.get_is_modal() and (
            self.get_is_text("Mail") or self.get_is_text("System message")
        )

    def get_card_upgrade_cost(self):
        matches = [re.fullmatch("Upgrade\n([0-9]+)", t.value) for t in self.texts]
        matches = [m for m in matches if m]
        if matches == []:
            return -1
        cost = int(matches[0].group(1))
        return cost

    def get_is_help_modal(self):
        help_ = [t for t in self.texts if t.value == "Help"] != []
        cancel = [t for t in self.texts if t.value == "Cancel"] != []
        return help_ and cancel and self.get_is_modal()

    def get_season_pass_level(self):
        level_text = [t.value for t in self.texts if "level" in t.value.lower()]
        remaining = [t.value for t in self.texts if "remaining" in t.value.lower()]
        # if remaining text is seen then
        # then season pass level is complete
        if remaining:
            return 80
        if level_text:
            level_texts = level_text[0].split()
            try:
                return int(level_texts[1])
            except (ValueError, IndexError):
                return -1
        else:
            return -1

    def get_is_everwinning_roulette(self):
        everwinning_roulette = [
            t for t in self.texts if t.value == "Everwinning Roulette"
        ]
        return everwinning_roulette != []

    def get_is_evr_store(self):
        evr_store = [t for t in self.texts if t.value == "Store"]
        evr_past_leaders = [t for t in self.texts if "Past leaders" in t.value]
        return evr_store and evr_past_leaders

    def get_is_expedition_screen(self):
        return [t for t in self.texts if t.value == "Expedition"]

    def get_is_quests_screen(self) -> bool:
        detected_text = " ".join(text.value.lower() for text in self.texts)
        targets = [
            {"primary", "quests"},
            {"seasonal", "quests"},
            {"career", "quests"},
            {"daily", "quests"},
            {"quests", "hero", "tavern"},
            {"festive", "quests"},
            {"quests", "clan"},
        ]
        words = set(re.findall(r"\w+", detected_text))
        return any(target.issubset(words) for target in targets)

    def get_is_festive_screen(self):
        return {
            "Activate\nStar Pass",
            "More\nrewards!",
        }.issubset(set([t.value for t in self.texts]))

    def get_is_festive_carousal(self):
        text_values = [t.value for t in self.texts]
        has_carousel = any("Carousel" in v for v in text_values)
        has_more = any(re.search(r"M[ao]re (Chips|Cookies)", v) for v in text_values)
        return has_carousel and has_more


class BotWorkerSignals(QObject):
    vision_time = pyqtSignal(float)
    display_img = pyqtSignal(object)
    eog_trophy = pyqtSignal(int)
    stop = pyqtSignal()
    deck_changed = pyqtSignal(list)
    game_mode_changed = pyqtSignal(str, bool, str, str)
    port_changed = pyqtSignal(int)
    account_changed = pyqtSignal(int, str, str, bool, str, str)
    sentry_dsn_changed = pyqtSignal(str)
    exception = pyqtSignal(object)
