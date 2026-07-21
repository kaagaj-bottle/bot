import cv2
import numpy as np
import pytest
from cv2 import imread
from pytest_mock import MockFixture

from rr.constants import ASSETS_DIR, WHITE
from rr.models import AllyMessage
from rr.vision.ads import get_ads
from rr.vision.ally_chat import get_ally_chat, get_is_quickchat_open
from rr.vision.blue_screen import get_is_blue_screen
from rr.vision.buttons import get_buttons
from rr.vision.cards import draw_cards, get_cards
from rr.vision.close_button import get_close_button
from rr.vision.connected_units import draw_connected_units, get_connected_units
from rr.vision.currencies import get_crystals, get_gold, get_magic_dust
from rr.vision.deck import get_deck
from rr.vision.dungeons import get_dungeon_down_arrows
from rr.vision.eog_stats import get_eog_trophy, get_eog_winrate
from rr.vision.exceptions import TemplateNotFound
from rr.vision.features import draw_features
from rr.vision.hero_spell import draw_hero_spell, get_hero_spell
from rr.vision.hist import get_hists_by_file
from rr.vision.in_game import get_is_heart, get_is_in_game
from rr.vision.knowledge_base import get_right_arrows
from rr.vision.mail import get_mail_notifs
from rr.vision.mana_info import draw_mana_info, get_mana_info
from rr.vision.merges import draw_merges, get_is_mergable_by_name, get_merges
from rr.vision.modifiers import (
    get_is_bad_luck,
    get_is_curse,
    get_is_modifiers_blocked,
    get_is_positive_modifier_select,
)
from rr.vision.nav import draw_nav, get_nav
from rr.vision.notif_badge import (
    get_expedition_notif_badges,
    get_mail_notif_badges,
    get_quest_notif_badges,
    get_store_chests_notif_badges,
    get_store_notif_badges,
)
from rr.vision.ocr import OCR
from rr.vision.ranks import get_rank_border_color
from rr.vision.shortcuts import draw_objects, get_objects, get_objects_in_threshed_img
from rr.vision.store import (
    draw_store_cards,
    get_is_magic_dust_exchange,
    get_is_store_workshop_active,
    get_store_cards,
)
from rr.vision.templates import get_template
from rr.vision.terms import get_terms_accept
from rr.vision.texts import draw_texts, get_text_has_color, get_texts_in_screen
from rr.vision.treasure_maps import (
    get_available_clan_treasure_maps,
    get_available_treasure_maps,
    get_selected_clan_treasure_maps,
    get_selected_treasure_maps,
)
from rr.vision.tutorial import (
    draw_tutorial_hand,
    get_faction_tutorial,
    get_is_tutorial_msg,
    get_tutorial_hand,
)
from rr.vision.tutorial_arrow import draw_tutorial_arrow, get_tutorial_arrow
from rr.vision.types import Text, Unit
from rr.vision.unit_mana_level import (
    draw_unit_mana_level,
    get_is_ready,
    get_unit_by_feature,
    get_unit_mana_level,
)
from rr.vision.units import draw_units, get_all_unit_names, get_all_units
from rr.vision.utils import (
    draw_arrow,
    draw_text_with_background,
    get_color_as_img,
    get_img_hash,
)
from rr.vision.wave import draw_wave, get_wave

ocr = OCR()


def test_get_hist_by_file():
    with pytest.raises(TemplateNotFound):
        get_hists_by_file("does_not_exist")


def test_get_template():
    with pytest.raises(TemplateNotFound):
        get_template("does_not_exist")


def test_leaderboards(mocker: MockFixture):
    # pytesseract_api requires pytesseract dlls
    mocker.patch("rr.vision.texts.image_to_string", return_value="Leaderboards")
    img = imread(str(ASSETS_DIR / "test_images" / "leaderboards0.png"))
    texts = get_texts_in_screen(img)[0]
    assert [t for t in texts if t.value == "Leaderboards"]


def test_reward_screen(mocker: MockFixture):
    # pytesseract_api requires pytesseract dlls
    mocker.patch("rr.vision.texts.image_to_string", return_value="Reaper")
    img = imread(str(ASSETS_DIR / "test_images" / "reward_screen0.png"))
    texts = get_texts_in_screen(img)[0]
    draw_texts(img, texts)
    assert [t for t in texts if t.value == "Reaper"]


def test_is_in_game():
    img = imread(str(ASSETS_DIR / "test_images" / "reward_screen0.png"))
    assert not get_is_in_game(img)

    img = imread(str(ASSETS_DIR / "test_images" / "leaderboards0.png"))
    assert not get_is_in_game(img)

    img = imread(str(ASSETS_DIR / "test_images" / "cards6.png"))
    assert not get_is_in_game(img)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game0.png"))
    assert get_is_in_game(img)


def test_get_all_units():
    all_units = get_all_unit_names()
    assert len(all_units) >= 62

    img = imread(str(ASSETS_DIR / "test_images" / "in_game0.png"))
    units = get_all_units(img, [])
    assert all(u.value == "empty" for u in units)

    unit_choices = ["bruiser", "bombardier", "chemist", "mime", "priestess"]
    units = get_all_units(img, unit_choices, check_curse=False)
    draw_units(img, units)
    expected_units = [
        ["bruiser", 1],
        ["bruiser", 2],
        ["chemist", 2],
        ["bruiser", 1],
        ["chemist", 2],
        ["empty", -1],
        ["bruiser", 2],
        ["mime", 2],
        ["bombardier", 2],
        ["mime", 2],
        ["empty", -1],
        ["empty", -1],
        ["empty", -1],
        ["bombardier", 1],
        ["bruiser", 2],
    ]
    for i, u in enumerate(units):
        assert u.value == expected_units[i][0]
        assert u.rank == expected_units[i][1]

    img = imread(str(ASSETS_DIR / "test_images" / "in_game1.png"))
    unit_choices = ["bruiser", "bombardier", "chemist", "mime", "priestess"]
    units = get_all_units(img, unit_choices)
    draw_units(img, units)
    expected_units = [
        ["empty", -1],
        ["bruiser", 2],
        ["chemist", 2],
        ["bruiser", 2],
        ["chemist", 2],
        ["empty", -1],
        ["bruiser", 2],
        ["mime", 2],
        ["bombardier", 2],
        ["priestess", 3],
        ["empty", -1],
        ["bruiser", 2],
        ["empty", -1],
        ["bombardier", 1],
        ["bruiser", 2],
    ]
    for i, u in enumerate(units):
        assert u.value == expected_units[i][0]
        assert u.rank == expected_units[i][1]

    img = imread(str(ASSETS_DIR / "test_images" / "in_game2.png"))
    unit_choices = ["bruiser", "bombardier", "chemist", "mime", "vampire"]
    units = get_all_units(img, unit_choices)
    draw_units(img, units)
    expected_units = [
        ["bruiser", 1],
        ["bruiser", 1],
        ["bruiser", 2],
        ["bruiser", 1],
        ["vampire", 1],
        ["bruiser", 2],
        ["bruiser", 1],
        ["chemist", 1],
        ["bombardier", 3],
        ["bruiser", 1],
        ["vampire", 3],
        ["bombardier", 1],
        ["vampire", 2],
        ["bruiser", 3],
        ["bruiser", 1],
    ]
    for i, u in enumerate(units):
        assert u.value == expected_units[i][0]
        assert u.rank == expected_units[i][1]

    img = imread(str(ASSETS_DIR / "test_images" / "in_game4.png"))
    unit_choices = ["boreas", "bruiser", "chemist", "vampire", "mime"]
    units = get_all_units(img, unit_choices)
    draw_units(img, units)
    expected_units = [
        ["vampire", 1],
        ["bruiser", 2],
        ["boreas", 1],
        ["chemist", 2],
        ["empty", -1],
        ["bruiser", 2],
        ["chemist", 3],
        ["bruiser", 2],
        ["boreas", 6],
        ["bruiser", 3],
        ["bruiser", 1],
        ["bruiser", 2],
        ["bruiser", 1],
        ["bruiser", 1],
        ["bruiser", 1],
    ]
    for i, u in enumerate(units):
        assert u.value == expected_units[i][0]
        assert u.rank == expected_units[i][1]

    img = imread(str(ASSETS_DIR / "test_images" / "in_game10.png"))
    unit_choices = [
        "boreas",
        "bruiser",
        "chemist",
        "bombardier",
        "mime",
        "pumpkin",
    ]
    units = get_all_units(img, unit_choices)
    draw_units(img, units)
    expected_units = [
        ["boreas", 1],
        ["chemist", 1],
        ["chemist", 2],
        ["empty", -1],
        ["boreas", 2],
        ["bruiser", 2],
        ["boreas", 5],
        ["bruiser", 4],
        ["empty", -1],
        ["bruiser", 3],
        ["pumpkin", 1],
        ["bombardier", 5],
        ["boreas", 7],
        ["boreas", 7],
        ["bombardier", 2],
    ]
    for i, u in enumerate(units):
        assert u.value == expected_units[i][0]
        assert u.rank == expected_units[i][1]

    # test purple crystals
    img = imread(str(ASSETS_DIR / "test_images" / "in_game14.png"))
    unit_choices = [
        "crystalmancer",
        "dryad",
        "catapult",
        "sharpshooter",
        "chemist",
    ]
    units = get_all_units(img, unit_choices)
    assert units[3].variant == "base"
    assert units[7].variant == "with_crystal"
    assert units[8].variant == "base"
    assert units[9].variant == "with_crystal"
    assert units[10].variant == "high_archanist"
    assert units[13].variant == "base"

    # test cursed
    img = imread(str(ASSETS_DIR / "test_images" / "in_game9.png"))
    unit_choices = [
        "sharpshooter",
        "bruiser",
        "chemist",
        "bombardier",
        "mime",
    ]
    cursed_idx = [10]
    units = get_all_units(img, unit_choices, check_curse=True)
    for i, u in enumerate(units):
        assert u.cursed == (i in cursed_idx)
    draw_units(img, units)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game15.png"))
    unit_choices = [
        "crystalmancer",
        "dryad",
        "catapult",
        "sharpshooter",
        "chemist",
    ]
    cursed_idx = [5, 10]
    units = get_all_units(img, unit_choices, check_curse=True)
    for i, u in enumerate(units):
        assert u.cursed == (i in cursed_idx)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game16.png"))
    unit_choices = [
        "crystalmancer",
        "dryad",
        "catapult",
        "sharpshooter",
        "chemist",
    ]
    units = get_all_units(img, unit_choices, check_curse=True)
    for u in units:  # no cursed tiles, king pudding blobs only
        assert not u.cursed

    img = imread(str(ASSETS_DIR / "test_images" / "in_game17.png"))
    unit_choices = [
        "crystalmancer",
        "dryad",
        "catapult",
        "sharpshooter",
        "chemist",
    ]
    cursed_idx = [4]
    units = get_all_units(img, unit_choices, check_curse=True)
    for i, u in enumerate(units):
        assert u.cursed == (i in cursed_idx)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game18.png"))
    unit_choices = [
        "crystalmancer",
        "dryad",
        "catapult",
        "sharpshooter",
        "chemist",
    ]
    cursed_idx = [7, 11]
    units = get_all_units(img, unit_choices, check_curse=True)
    for i, u in enumerate(units):
        assert u.cursed == (i in cursed_idx)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game19.png"))
    unit_choices = [
        "crystalmancer",
        "dryad",
        "catapult",
        "sharpshooter",
        "chemist",
    ]
    units = get_all_units(img, unit_choices, check_curse=True)
    for u in units:  # no cursed tiles
        assert not u.cursed

    with pytest.raises(TemplateNotFound):
        get_all_units(img, ["does_not_exist"])


def test_get_ads():
    # rr/assets/test_images/home0.png
    home_img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    store_img = imread(str(ASSETS_DIR / "test_images" / "store0.png"))
    assert len(get_ads(home_img)) == 0
    assert get_ads(store_img) == []


def test_get_merges():
    assert get_is_mergable_by_name("dryad", "bruiser")
    assert not get_is_mergable_by_name("bruiser", "dryad")

    unit_choices = ["bruiser", "bombardier", "chemist", "mime", "priestess"]
    img = imread(str(ASSETS_DIR / "test_images" / "in_game0.png"))
    units = get_all_units(img, unit_choices)
    pairs = get_merges(units)
    draw_merges(img, pairs)
    assert len(pairs) == 36

    # can not merge level 7 units because it's max
    pairs = get_merges([Unit(value="bruiser", rank=7), Unit(value="bruiser", rank=7)])
    assert not pairs


def test_get_mana_info():
    img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    mana, btn = get_mana_info(img, ocr)
    assert mana.value == -1
    img = imread(str(ASSETS_DIR / "test_images" / "in_game0.png"))
    mana, btn = get_mana_info(img, ocr)
    assert not btn.is_ready
    assert mana.value == 62
    img = imread(str(ASSETS_DIR / "test_images" / "in_game1.png"))
    mana, btn = get_mana_info(img, ocr)
    assert btn.is_ready
    assert mana.value == 297
    draw_mana_info(img, (mana, btn))


def test_get_hero_spell():
    img = imread(str(ASSETS_DIR / "test_images" / "in_game1.png"))
    spell = get_hero_spell(img)
    draw_hero_spell(img, spell)
    assert spell
    assert spell.is_ready

    img = imread(str(ASSETS_DIR / "test_images" / "leaderboards0.png"))
    spell = get_hero_spell(img)
    draw_hero_spell(img, spell)
    assert not spell


def test_get_quest_notif_badges():
    # rr/assets/test_images/home0.png
    img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    badges = get_quest_notif_badges(img)
    assert len(badges) == 1
    badges = get_store_notif_badges(img)
    assert len(badges) == 1

    # rr/assets/test_images/home1.png
    img = imread(str(ASSETS_DIR / "test_images" / "home1.png"))
    badges = get_quest_notif_badges(img)
    assert len(badges) == 0

    # rr/assets/test_images/home2.png
    img = imread(str(ASSETS_DIR / "test_images" / "home2.png"))
    badges = get_quest_notif_badges(img)
    assert len(badges) == 1

    # rr/assets/test_images/store2.png
    img = imread(str(ASSETS_DIR / "test_images" / "store2.png"))
    badges = get_store_chests_notif_badges(img)
    assert len(badges) == 2


def test_get_close_button():
    img = imread(str(ASSETS_DIR / "test_images" / "cards6.png"))
    objs = get_close_button(img)
    assert len(objs) == 1


def test_util_functions():
    color = np.array([34, 100, 234])
    img = get_color_as_img(color)
    assert np.all(img == color)


def test_get_unit_mana_level():
    img = imread(str(ASSETS_DIR / "test_images" / "in_game2.png"))
    all_units = ["bruiser", "bombardier", "chemist", "mime", "vampire"]
    mana_level = get_unit_mana_level(img, ocr)
    assert len(mana_level) == 5
    assert not mana_level[0].is_ready
    assert mana_level[1].is_ready
    assert mana_level[2].is_ready
    assert mana_level[3].is_ready
    assert mana_level[4].is_ready
    assert mana_level[0].unit_name == all_units[0]
    # bombardier image is updated, therefore this test fails
    # on old screenshots
    # assert mana_level[1].unit_name == all_units[1]
    assert mana_level[2].unit_name == all_units[2]
    assert mana_level[3].unit_name == all_units[3]
    assert mana_level[4].unit_name == all_units[4]
    draw_unit_mana_level(img, mana_level)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game9.png"))
    mana_level = get_unit_mana_level(img, ocr)
    assert len(mana_level) == 5

    img = imread(str(ASSETS_DIR / "test_images" / "in_game11.png"))
    mana_level = get_unit_mana_level(img, ocr)
    assert mana_level[0].level == 3
    assert mana_level[1].level == 1
    assert mana_level[2].level == 3
    assert mana_level[3].level == 1
    assert mana_level[4].level == 2

    img = imread(str(ASSETS_DIR / "test_images" / "in_game6.png"))
    mana_level = get_unit_mana_level(img, ocr)
    assert mana_level[0].level == 4
    assert mana_level[1].level == 3
    assert mana_level[2].level == 3
    assert mana_level[3].level == 3
    assert mana_level[4].level == 1

    img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    mana_level = get_unit_mana_level(img, ocr)
    assert mana_level == []

    img = imread(str(ASSETS_DIR / "test_images" / "unit3.png"))
    mana_level = get_unit_mana_level(img, ocr)
    assert mana_level == []


def test_get_currencies():
    img = imread(str(ASSETS_DIR / "test_images" / "knowledge0.png"))
    assert get_crystals(img, ocr) == 0
    assert get_gold(img, ocr) == 0
    assert get_magic_dust(img, ocr) == 0

    # rr/assets/test_images/home0.png
    img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    assert get_crystals(img, ocr) == 194
    assert get_gold(img, ocr) == 1333
    assert get_magic_dust(img, ocr) == 0

    # rr/assets/test_images/home1.png
    img = imread(str(ASSETS_DIR / "test_images" / "home1.png"))
    assert get_crystals(img, ocr) == 71
    assert get_gold(img, ocr) == 1048
    assert get_magic_dust(img, ocr) == 0

    # rr/assets/test_images/home2.png
    img = imread(str(ASSETS_DIR / "test_images" / "home2.png"))
    assert get_crystals(img, ocr) == 431
    assert get_gold(img, ocr) == 109177
    assert get_magic_dust(img, ocr) == 810


def test_get_dungeon_down_arrows():
    img = imread(str(ASSETS_DIR / "test_images" / "dungeons0.png"))
    assert len(get_dungeon_down_arrows(img)) == 1


def test_get_cards():
    img = imread(str(ASSETS_DIR / "test_images" / "cards0.png"))
    cards = get_cards(img)
    assert len(cards) == 16

    cards = get_cards(img)  # test cache
    assert len(cards) == 16

    img = imread(str(ASSETS_DIR / "test_images" / "cards1.png"))
    cards = get_cards(img)
    draw_cards(img, cards)
    assert len(cards) == 20

    img = imread(str(ASSETS_DIR / "test_images" / "cards3.png"))
    cards = get_cards(img, selected=True)
    draw_cards(img, cards)
    assert len(cards) == 1

    img = imread(str(ASSETS_DIR / "test_images" / "cards9.png"))
    cards = get_cards(img, selected=True)
    draw_cards(img, cards)
    assert len(cards) == 1

    # test unknown
    img = imread(str(ASSETS_DIR / "test_images" / "cards5.png"))
    cards = get_cards(img)
    assert len([c for c in cards if c.unit_name == "unknown"]) == 20


def test_get_nav():
    img = imread(str(ASSETS_DIR / "test_images" / "cards3.png"))
    nav = get_nav(img)
    draw_nav(img, nav)
    assert len(nav) == 5
    assert nav[0].name == "store"
    assert nav[1].name == "cards"
    assert nav[2].name == "battle"
    assert nav[3].name == "clan"
    assert nav[4].name == "event"
    assert nav[1].selected

    img = imread(str(ASSETS_DIR / "test_images" / "in_game0.png"))
    nav = get_nav(img)
    assert nav == []

    img = imread(str(ASSETS_DIR / "test_images" / "cards7.png"))
    nav = get_nav(img)
    assert nav == []


def test_get_right_arrow():
    img = imread(str(ASSETS_DIR / "test_images" / "knowledge0.png"))
    objs = get_right_arrows(img)
    assert len(objs) == 1


def test_get_is_tutorial_msg():
    img = imread(str(ASSETS_DIR / "test_images" / "tutorial0.png"))
    assert get_is_tutorial_msg(img)

    img = imread(str(ASSETS_DIR / "test_images" / "tutorial1.png"))
    assert get_is_tutorial_msg(img)

    img = imread(str(ASSETS_DIR / "test_images" / "gold_treasure_map0.png"))
    assert get_is_tutorial_msg(img)

    img = imread(str(ASSETS_DIR / "test_images" / "knowledge0.png"))
    assert get_is_tutorial_msg(img) == False


def test_get_tutorial_hand():
    img = imread(str(ASSETS_DIR / "test_images" / "tutorial0.png"))
    obj = get_tutorial_hand(img)
    assert obj

    img = imread(str(ASSETS_DIR / "test_images" / "gold_treasure_map0.png"))
    obj = get_tutorial_hand(img)
    assert obj

    draw_tutorial_hand(img, obj)


def test_get_deck():
    img = imread(str(ASSETS_DIR / "test_images" / "cards4.png"))
    obj = get_deck(img)
    assert len(obj) == 5
    assert obj[0].unit_name == "archer"
    assert obj[0].is_level_up
    assert not obj[1].is_level_up
    assert obj[2].unit_name == "fire_mage"
    assert obj[2].is_level_up
    assert obj[3].unit_name == "lightning_mage"
    assert obj[3].is_level_up
    assert obj[4].unit_name == "cold_mage"
    assert obj[4].is_level_up

    img = imread(str(ASSETS_DIR / "test_images" / "in_game0.png"))
    obj = get_deck(img)
    assert not obj


def test_eog_stats():
    img = imread(str(ASSETS_DIR / "test_images" / "eog0.png"))
    assert get_eog_trophy(img, ocr) == 2743
    assert get_eog_winrate(img, ocr) == 40


def test_get_is_heart():
    img = imread(str(ASSETS_DIR / "test_images" / "reward_screen0.png"))
    assert not get_is_heart(img)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game22.png"))
    assert get_is_heart(img)


def test_get_tutorial_arrow():
    img = imread(str(ASSETS_DIR / "test_images" / "tutorial1.png"))
    arrow = get_tutorial_arrow(img)
    assert arrow == ((-1, -1), (-1, -1))
    draw_tutorial_arrow(img, arrow)

    img = imread(str(ASSETS_DIR / "test_images" / "tutorial2.png"))
    arrow = get_tutorial_arrow(img)
    assert arrow == ((192, 512), (150, 559))
    draw_tutorial_arrow(img, arrow)


def test_draw_arrow():
    img = imread(str(ASSETS_DIR / "test_images" / "tutorial1.png"))
    p1, p2 = get_tutorial_arrow(img)
    assert p1 == (-1, -1)
    assert p2 == (-1, -1)
    draw_arrow(img, p1, p2)


def test_get_modifiers():
    img = imread(str(ASSETS_DIR / "test_images" / "in_game9.png"))
    assert not get_is_bad_luck(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game10.png"))
    assert not get_is_bad_luck(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game11.png"))
    assert get_is_bad_luck(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game13.png"))
    assert not get_is_bad_luck(img)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game5.png"))
    assert not get_is_curse(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game6.png"))
    assert not get_is_curse(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game10.png"))
    assert not get_is_curse(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game12.png"))
    assert not get_is_curse(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game13.png"))
    assert not get_is_curse(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game14.png"))
    assert not get_is_curse(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game16.png"))
    assert not get_is_curse(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game19.png"))
    assert not get_is_curse(img)
    img = imread(str(ASSETS_DIR / "test_images" / "in_game8.png"))
    assert get_is_curse(img)


def test_get_is_modifiers_blocked():
    img = imread(str(ASSETS_DIR / "test_images" / "in_game11.png"))
    assert not get_is_modifiers_blocked(img)

    img = imread(str(ASSETS_DIR / "test_images" / "in_game12.png"))
    assert get_is_modifiers_blocked(img)


def test_get_connected_units():
    img = imread(str(ASSETS_DIR / "test_images" / "in_game0.png"))
    all_units = get_all_units(img, ["bruiser"])
    connected_units = get_connected_units(all_units, ["bruiser"])
    assert len(connected_units) == 3
    draw_connected_units(img, connected_units)


def test_draw_objects():
    img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    draw_objects(
        img,
        [((0, 0, 10, 10), 5)],
        draw_rect=True,
        score_display="hamming_dist",
    )
    draw_objects(
        img,
        [((0, 0, 10, 10), 0.3)],
        draw_rect=True,
        score_display="normed_dist",
    )


def test_get_buttons():
    img = imread(str(ASSETS_DIR / "test_images" / "store3.png"))
    btns = get_buttons(img)
    assert len(btns) == 1


def test_get_available_treasure_maps():
    img = imread(str(ASSETS_DIR / "test_images" / "dungeons1.png"))
    assert not get_available_treasure_maps(img)

    img = imread(str(ASSETS_DIR / "test_images" / "dungeons2.png"))
    assert get_available_treasure_maps(img)

    img = imread(str(ASSETS_DIR / "test_images" / "clan0.png"))
    assert not get_available_clan_treasure_maps(img)

    img = imread(str(ASSETS_DIR / "test_images" / "clan2.png"))
    assert get_available_clan_treasure_maps(img)


def test_get_selected_treasure_maps():
    img = imread(str(ASSETS_DIR / "test_images" / "dungeons1.png"))
    assert len(get_selected_treasure_maps(img)) == 1

    img = imread(str(ASSETS_DIR / "test_images" / "dungeons2.png"))
    assert not get_selected_treasure_maps(img)

    img = imread(str(ASSETS_DIR / "test_images" / "clan0.png"))
    assert not get_selected_clan_treasure_maps(img)

    img = imread(str(ASSETS_DIR / "test_images" / "clan1.png"))
    assert get_selected_clan_treasure_maps(img)


def test_get_mail_notifs():
    img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    assert not get_mail_notifs(img)

    img = imread(str(ASSETS_DIR / "test_images" / "home11.png"))
    assert get_mail_notifs(img)


def test_expedition_notif_badges():
    # rr/assets/test_images/home0.png
    img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    assert not get_expedition_notif_badges(img)

    # rr/assets/test_images/home2.png
    img = imread(str(ASSETS_DIR / "test_images" / "home2.png"))
    assert get_expedition_notif_badges(img) != []


def test_get_unit_by_feature():
    img = imread(str(ASSETS_DIR / "units50x50" / "alchemist.png"))
    match_with = str(ASSETS_DIR / "units50x50" / "bombardier.png")
    matches = get_unit_by_feature(img, match_with)
    matches = get_unit_by_feature(img, match_with, resize=(250, 250))
    draw_features(matches)


def test_draw_texts():
    img = np.zeros((100, 100, 3), np.uint8)
    draw_texts(img, [Text(value="", rect=(0, 0, 10, 10))], draw_empty=False)
    get_text_has_color(img, Text(value="", rect=(0, 0, 10, 10)), np.array([0, 0, 0]))


def test_get_objects():
    img = imread(str(ASSETS_DIR / "test_images" / "dungeons0.png"))
    threshed_img = cv2.inRange(img, WHITE, WHITE)
    roi = (183, 288, 115, 33)
    assert get_objects_in_threshed_img(threshed_img, roi=roi)

    assert not get_objects(img, WHITE, roi=roi, max_height=1)
    assert not get_objects(img, WHITE, roi=roi, min_width=1000)
    assert not get_objects(img, WHITE, roi=roi, max_width=1)
    assert not get_objects(img, WHITE, roi=roi, min_aspect_ratio=1000)
    assert not get_objects(img, WHITE, roi=roi, max_aspect_ratio=0.001)


def test_get_mail_notif_badges():
    img = imread(str(ASSETS_DIR / "test_images" / "mail0.png"))
    assert len(get_mail_notif_badges(img)) == 1


def test_get_rank_border_color(mocker: MockFixture):
    path = ASSETS_DIR / "units" / "bombardier" / "base1.png"
    color = get_rank_border_color(path)
    assert tuple(color) == (163, 217, 249)
    with pytest.raises(TemplateNotFound):
        img = np.zeros((100, 100, 3), np.uint8)
        mocker.patch("cv2.imread", return_value=img)
        get_rank_border_color("test.png")


def test_get_is_store_workshop_active():
    img = imread(str(ASSETS_DIR / "test_images" / "store7.png"))
    assert not get_is_store_workshop_active(img)

    img = imread(str(ASSETS_DIR / "test_images" / "store8.png"))
    assert get_is_store_workshop_active(img)


def test_get_is_magic_dust_exchange():
    img = imread(str(ASSETS_DIR / "test_images" / "store7.png"))
    assert not get_is_magic_dust_exchange(img)

    img = imread(str(ASSETS_DIR / "test_images" / "store8.png"))
    assert get_is_magic_dust_exchange(img)


def test_get_store_cards():
    img = imread(str(ASSETS_DIR / "test_images" / "store4.png"))
    cards = get_store_cards(img, ocr)
    assert len(cards) == 6
    assert len([c for c in cards if c.is_active]) == 5
    assert len([c for c in cards if not c.is_active]) == 1
    assert len([c for c in cards if c.currency == "gold"]) == 4
    assert len([c for c in cards if c.currency == "crystal"]) == 1
    assert len([c for c in cards if c.value == 2800]) == 1
    assert len([c for c in cards if c.is_gift]) == 0

    img = imread(str(ASSETS_DIR / "test_images" / "store5.png"))
    cards = get_store_cards(img, ocr)
    assert len(cards) == 6

    img = imread(str(ASSETS_DIR / "test_images" / "store6.png"))
    cards = get_store_cards(img, ocr)
    assert len(cards) == 3

    draw_store_cards(img, cards)


def test_get_wave():
    img = imread(str(ASSETS_DIR / "test_images" / "in_game16.png"))
    wave = get_wave(img)
    assert wave.progress == -1

    img = imread(str(ASSETS_DIR / "test_images" / "in_game18.png"))
    wave = get_wave(img)
    assert wave.progress < 0.1

    img = imread(str(ASSETS_DIR / "test_images" / "in_game19.png"))
    wave = get_wave(img)
    assert 0.4 < wave.progress < 0.6

    img = imread(str(ASSETS_DIR / "test_images" / "in_game20.png"))
    wave = get_wave(img)
    assert wave.progress > 0.8

    draw_wave(img, wave)


def test_get_is_blue_screen():
    img = imread(str(ASSETS_DIR / "test_images" / "home5.png"))
    assert get_is_blue_screen(img)

    img = imread(str(ASSETS_DIR / "test_images" / "home3.png"))
    assert not get_is_blue_screen(img)


def test_get_is_ready():
    img = imread(str(ASSETS_DIR / "test_images" / "pixel.png"))
    assert get_is_ready(img) == False


def test_get_img_hash():
    img = imread(str(ASSETS_DIR / "test_images" / "reward_screen0.png"))
    assert get_img_hash(img) == "2200dff075a14ec95aa811a7cd7f0d05"


def test_draw_text_with_background():
    img = imread(str(ASSETS_DIR / "test_images" / "in_game1.png"))
    text = "OVERFLOW_TEXT_TEST"
    loc = (500, 30)
    draw_text_with_background(img, text, loc)
    assert np.count_nonzero(img) > 0


def test_get_tutorial_hand_width_filter():
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    cv2.rectangle(img, (10, 10), (70, 40), (219, 209, 181), -1)
    result = get_tutorial_hand(img)
    assert result is None


def test_get_terms_accept():
    img = imread(str(ASSETS_DIR / "test_images" / "terms.png"))
    rect = get_terms_accept(img)
    assert rect == (116, 194, 248, 18)


def test_get_is_positive_modifier_select():
    img = imread(str(ASSETS_DIR / "test_images" / "in_game21.png"))
    is_positive_modifier_select = get_is_positive_modifier_select(img)
    assert is_positive_modifier_select == True


def test_get_ally_chat():
    img = imread(str(ASSETS_DIR / "test_images" / "ally_chat1.png"))
    assert get_ally_chat(img) == AllyMessage.THANKS

    img = imread(str(ASSETS_DIR / "test_images" / "ally_chat2.png"))
    assert get_ally_chat(img) == AllyMessage.HELP

    img = imread(str(ASSETS_DIR / "test_images" / "ally_chat3.png"))
    assert not get_ally_chat(img)


def test_get_faction_tutorial():
    img = imread(str(ASSETS_DIR / "test_images" / "tutorial3.png"))
    rect = get_faction_tutorial(img)
    assert rect == (97, 709, 81, 90)

    img = imread(str(ASSETS_DIR / "test_images" / "home0.png"))
    rect = get_faction_tutorial(img)
    assert rect == None


def test_get_is_quickchat_open():
    img = imread(str(ASSETS_DIR / "test_images" / "ally_chat1.png"))
    assert get_is_quickchat_open(img)

    img = imread(str(ASSETS_DIR / "test_images" / "ally_chat3.png"))
    assert get_is_quickchat_open(img)
