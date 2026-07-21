import random
import time

from websocket import WebSocket

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import ONE_WAY_WILDCARD_UNITS
from rr.controls.shortcuts_web import click_on_rect
from rr.controls.web_controls import swipe
from rr.labels import RECTANGLES
from rr.utils.hero_spell_logic import get_is_cast_hero_spell
from rr.utils.merge_logic import get_good_merges
from rr.vision.types import Unit


def merge_units(ws: WebSocket, unit1: Unit, unit2: Unit) -> None:
    x1, y1, w1, h1 = unit1.rect
    x2, y2, w2, h2 = unit2.rect
    center1 = (x1 + w1 // 2, y1 + h1 // 2)
    center2 = (x2 + w2 // 2, y2 + h2 // 2)
    swipe(ws, center1, center2)


def handle_in_game(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    session = action_args.session
    unit_choices = state.get_unit_choices()
    ideal_count = config.get_ideal_count(unit_choices)
    good_merges = get_good_merges(
        state.all_units,
        state.merges,
        ideal_count,
    )
    level_up_unit_names = config.get_level_up_unit(unit_choices)
    non_empty_units = [u for u in state.all_units if u.value != "empty"]

    if state.is_positive_modifier_select:
        click_on_rect(
            web.ws,
            random.choice([RECTANGLES["pver_modifier1"], RECTANGLES["pve_modifier2"]]),
        )
        time.sleep(0.1)

    if state.modifiers_blocked:
        logger.info("Modifiers are block by tutorial hand, removing...")
        click_on_rect(web.ws, RECTANGLES["modifier1"])
        time.sleep(0.1)

    # TODO: mana level priority
    # TODO: least amount of units on board to mana level up
    if len(state.unit_mana_levels) == 5:
        current_mana = state.mana.value
        for name in level_up_unit_names:
            if name not in unit_choices:
                continue
            idx = unit_choices.index(name)
            unit = state.unit_mana_levels[idx]
            if unit.is_ready and current_mana >= unit.mana_cost:
                logger.info(f"Leveling up {name}...")
                click_on_rect(web.ws, unit.rect)
                current_mana -= unit.mana_cost
                time.sleep(0.1)

    empty_tiles = [u for u in state.all_units if u.value == "empty"]
    empty_cursed_tiles = [u for u in empty_tiles if u.cursed]
    curse_prob = (
        len(empty_cursed_tiles) / len(empty_tiles) if len(empty_tiles) > 0 else 0
    )
    if state.mana_btn.is_ready:
        #  6.66%  -> 15 empty tiles
        #  7.14%  -> 14 empty tiles
        #  7.69   -> 13 empty tiles
        #  8.33   -> 12 empty tiles
        #  9.09   -> 11 empty tiles
        # 10.00   -> 10 empty tiles
        # 11.11   ->  9 empty tiles
        # 12.15   ->  8 empty tiles
        # 14.28   ->  7 empty tiles
        if curse_prob <= 0.10:
            repeat = 5 if len(non_empty_units) == 0 else 1
            logger.info("Spawning units...")
            for _ in range(repeat):
                click_on_rect(
                    web.ws,
                    state.mana_btn.rect,
                )
                time.sleep(0.1)
        else:
            logger.negative(
                f"Spawning disabled. {int(curse_prob * 100)}% chance of"
                " spawnning in cursed tile."
            )

    if (
        good_merges
        and not state.is_bad_luck
        and (not config.get_is_pve_booster() or session.pve_helper_merge_enabled)
    ):
        units, priority = good_merges[0]
        priority_order = ONE_WAY_WILDCARD_UNITS
        unit1, unit2 = sorted(
            (units),
            key=lambda u: (
                priority_order.index(u.value) if u.value in priority_order else 100
            ),
        )
        logger.info(
            f"Merging {unit1.value} -> {unit2.value}, rank={unit1.rank},"
            f" priority={priority}"
        )
        merge_units(web.ws, unit1, unit2)
        if (
            (unit1.value == "shaman" and unit2.value == "shaman")
            or (unit1.value == "shaman" and unit2.value == "mime")
            or (unit1.value == "mime" and unit2.value == "shaman")
        ):
            storage.shaman_merges += 1
            storage.save()
            logger.info(f"Shaman merges: {storage.shaman_merges}")
    if state.hero_spell and get_is_cast_hero_spell(action_args):
        logger.info("Casting hero spell...")
        click_on_rect(
            web.ws,
            state.hero_spell.rect,
        )
        time.sleep(0.1)
