from pathlib import Path
from typing import Optional, Union

import numpy as np

# manager credentials
# NOTE: this is the only instance where
# storing credentials in source code is
# acceptable, generally, storing password
# in code is bad, but this makes setting up
# the bot much easier
# total cards = 77, legendary = 41 (as of Dec 2025)
# keep wind_archer above archer for template matching priority
CARDS: dict[str, bool] = {
    "alchemist": False,
    "wind_archer": False,
    "archer": False,
    "banner": False,
    "banshee": True,
    "bard": True,
    "blade_dancer": True,
    "bombardier": False,
    "boreas": True,
    "bruiser": True,
    "catapult": False,
    "chemist": False,
    "clock_of_power": True,
    "clown": False,
    "cold_elemental": False,
    "cold_mage": False,
    "corsair": True,
    "crystalmancer": False,
    "cultist": True,
    "demon_hunter": True,
    "demonologist": True,
    "dryad": True,
    "earth_elemental": False,
    "enchanted_sword": True,
    "engineer": False,
    "executioner": False,
    "fire_mage": False,
    "franky": True,
    "frost": True,
    "gargoyle": False,
    "genie": True,
    "grindstone": False,
    "gunslinger": True,
    "harlequin": True,
    "hex": True,
    "hunter": False,
    "inquisitor": True,
    "ivy": False,
    "knight_statue": True,
    "kobold": True,
    "lightning_mage": False,
    "magic_cauldron": False,
    "meteor": True,
    "mime": False,
    "minotaur": True,
    "monk": True,
    "phoenix": True,
    "plague_doctor": False,
    "poisoner": False,
    "portal_keeper": False,
    "portal_mage": False,
    "priestess": False,
    "pyrotechnic": False,
    "reaper": False,
    "riding_hood": True,
    "robot": True,
    "rogue": False,
    "scrapper": True,
    "sea_dog": True,
    "sentry": False,
    "shaman": True,
    "sharpshooter": False,
    "spirit_master": True,
    "stasis": True,
    "summoner": True,
    "tesla": True,
    "thrower": False,
    "thunderer": False,
    "trapper": True,
    "treant": True,
    "twilight_ranger": True,
    "twins": True,
    "valkyrie": True,
    "vampire": False,
    "witch": True,
    "wukong": True,
    "zealot": False,
}

HERO_NAMES = [
    "bestie",
    "captain",
    "elementalist",
    "flicker",
    "fortuna",
    "gadget",
    "jay",
    "lucia",
    "mari",
    "mermaid",
    "necromancer",
    "snowflake",
    "trickster",
    "zeus",
]

SUPPORTED_RESOLUTIONS = [(480, 800)]
SCREEN_RESOLUTION = (3200, 1800)
LEGENDARY_CARDS_COST = 40000
COPY_UNITS: list[str] = ["harlequin", "clown"]

# units that can be merged with any other unit
TWO_WAY_WILDCARD_UNITS = ["mime"]
ONE_WAY_WILDCARD_UNITS = [
    "mime",  # even being twoway wildcard, it behaves like oneway wildcard while merging with units like pk
    "portal_keeper",
    "harlequin",
    "clown",
    "dryad",
    "magic_drum",
    "gift",
]
# order of these cardnames matters, arranged in order we want them merged
# rr\actions\handle_in_game.py:107

# Units to buy from Shop
PREFERENCE_UNITS = [
    "engineer",
    "hunter",
]

# file paths
# tessseract lib, platform tools and bot config files are stored in ~/rr-bot
C = Path("C:/")
HOME = Path.home()
BASE_DIR = Path(__file__).parent.parent
LOGS_DIR = HOME / "rr-bot" / "logs"
ASSETS_DIR = BASE_DIR / "rr" / "assets"
TESSLIB_DIR = HOME / "rr-bot" / "tesseract-lib"
TESSLIB_FILE = "org.sw.demo.google.tesseract.libtesseract-5.3.3.dll"
TESSLIB_PATH = TESSLIB_DIR / TESSLIB_FILE
TESSDATA_PATH = TESSLIB_DIR / "tessdata"
BOT_CONF_DIR = HOME / "rr-bot"
SCREENSHOT_DIR = HOME / "rr-bot" / "screenshots"
USER_PROFILES_DIR = HOME / "rr-bot" / "user_profiles"
OCR_DIR = ASSETS_DIR / "ocr_models"
BRAVE_PORTABLE_PATH = C / "Brave" / "brave-portable.exe"
CURRENCY_ICONS_DIR = ASSETS_DIR / "currency_icons"


# colors
WHITE = np.array([255, 255, 255])
WHITE_1 = np.array([253, 254, 255])
EPIC = np.array([241, 124, 216])  # purple
ORANGE = np.array([0, 174, 255])  # press to continue color
YELLOW = np.array([0, 218, 254])
YELLOW_1 = np.array([49, 215, 255])
YELLOW_2 = np.array([15, 217, 244])
YELLOW_3 = np.array([38, 233, 247])
YELLOW_4 = np.array([0, 126, 198])
YELLOW_5 = np.array([0, 210, 251])
EXPEDITION_AVAILABLE = np.array([41, 201, 255])  # yellow
ADD_EXPEDITION_HERO = np.array([85, 249, 255])  # yellow
START_EXPEDITION = np.array([21, 161, 252])  # yellow
EXPEDITION_FREE_REWARD = np.array([0, 218, 138])  # green
COLLECT_EXPEDITION = np.array(
    [22, 231, 203]
)  # green with number of available expedition to collect in white digit
RARE_COLOR = np.array([251, 223, 59])  # cyan
COLLECT_REWARD_COLOR = np.array([0, 102, 218])  # big button in home screen
MANA_COLOR = np.array([244, 255, 178])
WATCH_AD_BUTTON_COLOR = np.array([60, 53, 211])  # red
AD_BUTTON_COLOR = np.array([227, 76, 190])  # purple
AD_BUTTON_COLOR1 = np.array([255, 70, 178])  # purple
AD_BUTTON_COLOR2 = np.array([225, 77, 189])
GREEN_NOTIF_BADGE_COLOR = np.array([21, 230, 200])
YELLOW_NOTIF_BADGE_COLOR = np.array([40, 198, 255])
FACTION_SELECT_YELLOW = np.array([0, 171, 255])
PURPLE_NOTIF_BADGE_COLOR = np.array([190, 66, 146])
RED_NOTIF_BADGE_COLOR = np.array([65, 83, 250])
CLOSE_BUTTON_COLOR = np.array([65, 62, 190])  # red
COLLECT_BUTTON_COLOR = np.array([19, 214, 156])  # green
COLLECT_BUTTON_COLOR1 = np.array([0, 219, 140])  # green
EPIC_GIFT_COLLECT_COLOR = np.array([0, 229, 116])
TOP_CURRENCY_BAR_BG_COLOR = np.array([52, 27, 4])
LEVEL_UP_COLOR = np.array([249, 177, 62])  # blue
LEVEL_UP_COLOR_2 = np.array([93, 244, 144])  # light green
LATEST_FLOOR_BUTTON_COLOR = np.array([0, 183, 255])
TUTORIAL_ARROW_COLOR = np.array([28, 230, 181])  # green
CURSED_TILE_COLOR_LOW = np.array([100, 0, 70])  # purple
CURSED_TILE_COLOR_UPP = np.array([190, 60, 130])  # purple
STORE_TAB_ACTIVE_COLOR = np.array([237, 174, 39])
STORE_CARD_ACTIVE_COLOR = np.array([178, 108, 0])
STORE_CARD_INACTIVE_COLOR = np.array([142, 91, 23])
STORE_CARD_GIFT_COLOR = np.array([0, 141, 77])
STORE_BLACKSMITH_GIFT_COLOR = np.array([0, 141, 0])
STORE_CARD_BLACKSMITH_INACTIVE = np.array([100, 88, 79])
CRYSTAL_COLOR = np.array([222, 27, 173])
GOLD_COLOR = np.array([61, 229, 246])
MAGIC_BELLS_COLOR = np.array([0, 205, 255])
RUNE_KEYS_COLOR = np.array([0, 205, 255])
ESSENCE_COLOR = np.array([0, 205, 255])
NAME_EDIT_BUTTON_COLOR = np.array([251, 141, 20])  # blue
AVAILABLE_TRESURE_MAP_COLOR = np.array([239, 118, 40])  # blue
HOME_MAIL_NOTIF_COLOR = np.array([35, 214, 251])  # yellow
TERMS_ACCEPT_COLOR = np.array([215, 65, 1])  # blue
# color of last row of "finding match" screen (blue screen)
BLUE_SCREEN_COLOR_LOW = np.array([71, 38, 10])
BLUE_SCREEN_COLOR_UPP = np.array([84, 46, 13])
ALLY_CHAT_COLOR = np.array([86, 60, 0])
CARD_TALENT_ASCEND = np.array([95, 245, 145])
CARD_INFO_BUTTON = np.array([226, 111, 35])
CARD_INFO_BUTTON_1 = np.array([239, 118, 38])
QUICKCHAT_BG = np.array([251, 215, 170])  # blue
PVE_MODIFIER_RECT_COLOR = np.array([48, 42, 174])  # red
CONT_LEGAL_TERMS = np.array([65, 65, 65])  # red
NEW_KNOWLEDGE = np.array([44, 175, 243])  # yellow
MORE_KNOWLEDGE = np.array([9, 37, 52])
GIFT = np.array([44, 34, 166])  # red
BLACK = np.array([0, 0, 0])
TWITCH_LOGO = np.array([251, 84, 141])
GRAY = np.array([65, 65, 65])
LIGHT_ORANGE = np.array([77, 202, 255])
CLOSE_CLAN_CHAT = np.array([58, 83, 250])  # red
TALENT_ASCEND_COLOR = np.array([24, 231, 203])  # green
FESTIVAL_PRESENT = np.array([52, 157, 85])  # green
TROPHY_REWARD = np.array([170, 76, 154])  # orchid
HERO_ABILITY_NOTIF = np.array([19, 227, 198])  # green
HERO_UPGRADED = np.array([166, 255, 25])
NEW_HERO_ABILITY = np.array([22, 150, 255])
WHITE_2 = np.array([127, 127, 127])
EXP_TUT = np.array([72, 54, 39])
SUMMONING_COLOR = np.array([16, 32, 69])
GREY_RANK_OUTLINE = np.array([169, 169, 169])
SP_REWARD_COLOR = np.array([64, 209, 240])
FESTIVE_CARDS_EXCHANGE = np.array([19, 214, 156])
FESTIVE_CARDS_COLLECTION = np.array([239, 118, 38])
MORE_CHIPS_NOTIF = np.array([201, 70, 159])
MORE_SPINS = np.array([21, 214, 156])
CARD_COUNT = np.array([200, 200, 200])
SUPER_QUEST_COLOR = np.array([64, 207, 255])  # yellow
CLAN_ALL_REWARDS = np.array([0, 207, 159])
DRAGON_RIFT_EYE = np.array([214, 195, 152])
DRAGON_RIFT_WING = np.array([198, 216, 217])
DRAGON_RIFT_OUTLINE = np.array([70, 71, 245])
MANA_BOTTLE_COLOR = np.array([255, 248, 0])
SPELL_SELECT = np.array([24, 162, 252])
DAILY_UNLOCK = np.array([5, 35, 54])
RIFT_SPELL_COLOR = np.array([184, 227, 247])
EVENT_COIN_COLOR = np.array([242, 255, 184])
TEXT_COLORS = [
    WHITE,
    WHITE_1,
    EPIC,
    ORANGE,
    YELLOW,
    YELLOW_1,
    YELLOW_2,
    YELLOW_3,
    YELLOW_5,
    RARE_COLOR,
    COLLECT_REWARD_COLOR,
]
# color for the bottom part of the hand
BOTTOM_HAND_COLOR = np.array([193, 177, 130])

BLOCKED_TILES = ["gazer"]

# decks are sorted in ascending order of priority
# deck order: dungeon floor, card_name, level_up, ideal_count, talents(optional)
decks: list[
    tuple[
        int,  # dungeon floor
        list[Union[tuple[str, bool, int], tuple[str, bool, int, Optional[str]]]],
    ]
] = [
    (
        1,
        [
            ("archer", True, 15),
            ("poisoner", True, 15),
            ("fire_mage", True, 15),
            ("lightning_mage", True, 15),
            ("cold_mage", True, 15),
        ],
    ),
    (
        1,
        [
            ("engineer", True, 15),
            ("hunter", True, 4, "RRR"),
            ("lightning_mage", True, 2),
            ("cold_mage", False, 0),
            ("priestess", False, 0, "LL"),
        ],
    ),
    (
        2,
        [  # Can reach upto 2000 trophies
            ("engineer", True, 15),
            ("hunter", True, 4, "RRR"),
            ("mime", False, 0),
            ("portal_keeper", False, 0),
            ("priestess", False, 0, "LL"),
        ],
    ),
    (
        3,
        [  # Can reach upto 2500 trophies
            ("crystalmancer", True, 4),
            ("ivy", True, 1),
            ("bombardier", True, 15),
            ("mime", False, 0),
            ("priestess", False, 0, "LL"),
        ],
    ),
    (
        3,
        [
            ("hunter", True, 15, "RRR"),
            ("priestess", False, 0, "LL"),
            ("mime", False, 0),
            ("clown", False, 0),
            ("sharpshooter", True, 4, "LR"),
        ],
    ),
    (
        4,
        [  # Can reach upto 4000 trophies
            ("bruiser", True, 15),
            ("bombardier", False, 1),
            ("cold_mage", False, 1),
            ("mime", False, 0),
            ("priestess", False, 0, "LL"),
        ],
    ),
    (
        4,
        [
            ("hunter", True, 15, "RRR"),
            ("priestess", False, 0, "LL"),
            ("mime", False, 0),
            ("clown", False, 0),
            ("dryad", False, 0),
        ],
    ),
    (
        5,
        [
            ("hunter", True, 15, "RRR"),
            ("priestess", False, 0, "LL"),
            ("mime", False, 0),
            ("harlequin", False, 0),
            ("dryad", False, 0),
        ],
    ),
]

# custom codes/names for the corresponding decks above (same order and length)
deck_codes: list[str] = [
    "Archer",
    "Engineer1",
    "Engineer2",
    "Crystal",
    "HunterSharp",
    "Bruiser",
    "HunterDryad1",
    "HunterDryad2",
]


# constant values
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 860
OFFSET_TOP = 120
OFFSET_RIGHT = 30
FESTIVE_MAGIC_DUST_COST = 200


# currencies with "current/max" format - digits to strip from end
# e.g. "4/6" reads as "46", strip 1 digit to get "4"
# e.g. "2/20" reads as "220", strip 2 digits to get "2"
STRIP_DIGITS = {
    "page_of_secrets": 1,  # x/6 -> strip 1
    "experiment_coin": 4,  # x/3600 -> strip 4
    "legendary_fragment": 2,  # x/10 -> strip 2
}

# faction cores
FACTION_CORES = [
    "fa_core",
    "mc_core",
    "ts_core",
    "kl_core",
    "dd_core",
]
