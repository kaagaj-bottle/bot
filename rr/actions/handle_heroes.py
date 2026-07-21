import re
import time

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import COLLECT_BUTTON_COLOR
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.controls.web_controls import click
from rr.labels import RECTANGLES
from rr.utils.cards import find_card_name
from rr.vision.texts import get_text_has_color
from rr.vision.types import Card


def handle_heroes(action_args: ActionArgs) -> bool:
    """
    Handles hero-related actions:
    - summon new heroes
    - upgrade heroes and their abilities
    - scan heroes names
    """
    config = action_args.config
    state = action_args.state
    session = action_args.session
    ws = action_args.web.ws
    texts = action_args.state.texts
    img = action_args.state.img

    if not session.scan_heroes:
        return False

    summon = [
        t
        for t in texts
        if t.value == "Summon" and get_text_has_color(img, t, COLLECT_BUTTON_COLOR)
    ]
    if summon:
        # summon new heroes
        logger.info("Summoning new hero...")
        click_on_text(ws, summon)
        return True

    if state.is_hero_upgraded:
        logger.info("Hero upgraded to new level.")
        click(ws, (100, 100), delay=2)
        return True

    abilities = next(
        (t for t in texts if "Abilities" in t.value),
        None,
    )
    upgrade = [
        t
        for t in texts
        if re.search(r"U[pr]grad[ec]", t.value)
        and get_text_has_color(img, t, COLLECT_BUTTON_COLOR)
    ]
    if abilities:
        # upgrade hero abilities
        if upgrade and state.get_is_modal():
            logger.info("Upgrading hero abilities...")
            click_on_rect(ws, upgrade[-1].rect, delay=2)  # upgrade the first ability
        elif state.is_new_ability_avail:
            logger.info("Clicking on new ability...")
            click_on_rect(ws, state.is_new_ability_avail)
        else:
            logger.info("No ability points available.")
            click_on_rect(ws, RECTANGLES["hero_info"])
        return True

    if state.is_hero_ability_avail:
        logger.info("Navigating to hero abilities...")
        click_on_rect(ws, RECTANGLES["hero_abilities"], delay=2)
        return True

    hero = [t for t in texts if t.value == "Hero Collection"]
    # check if we are in hero screen and if not, navigate to hero screen and select first hero
    if state.get_is_card_screen():
        nav_rect = state.get_nav_rect("cards")
        if not (state.get_is_card_screen_top() and hero):
            if nav_rect:
                click_on_rect(ws, nav_rect)
                time.sleep(0.1)
                click_on_rect(ws, RECTANGLES["hero"])
                return True
        if state.selected_heroes:
            card = state.selected_heroes[0]
            if card.level_up_rect != (-1, -1, -1, -1):
                click_on_rect(ws, card.level_up_rect)
            elif card.info_rect != (-1, -1, -1, -1):
                click_on_rect(ws, card.info_rect)
            else:
                logger.warning("No valid info or upgrade button found for this card.")
                if nav_rect:
                    click_on_rect(ws, nav_rect)
                    time.sleep(0.1)
                    click_on_rect(ws, RECTANGLES["hero"])
            return True

        if state.first_hero:
            logger.info("Selecting first hero...")
            click_on_rect(ws, state.first_hero, delay=25)
            return True

    if not state.get_is_modal():
        # return if not inside hero info screen
        return False

    # check for hero upgrade
    upgrade = next(
        (
            t
            for t in texts
            if t.value.startswith("Upgrade")
            and get_text_has_color(img, t, COLLECT_BUTTON_COLOR)
        ),
        None,
    )
    if upgrade and config.upgrade_cards and state.get_is_modal():
        # upgrade hero if upgrade button is green and we have enough gold to upgrade
        cost = state.get_card_upgrade_cost()
        reserve = config.reserve_gold
        captain = [t for t in texts if t.value == "Captain"]
        # check errors
        error = True
        if state.gold < 0:
            logger.error("Gold detection issue.")
        elif cost < 0:
            logger.error("Can not afford hero upgrade.")
        elif state.gold - cost < reserve:
            logger.error("Can not afford hero upgrade.")
            logger.error(f"gold={state.gold},cost={cost},reserve={reserve}")
        elif not captain:
            logger.error("Hero is not captain, skipping...")
        else:
            error = False

        # deselect if error else level up hero
        if not error:
            logger.info("Upgrading hero...")
            click_on_rect(ws, upgrade.rect)
            time.sleep(1)
            return True

    # now proceed with hero name detection
    hero_name = find_card_name(texts, hero=True)
    if hero_name:
        scan_complete = not state.is_hero_upgraded and (
            not state.is_next_card_button
            or not (state.get_is_text("Selected!") or state.get_is_text("Select"))
        )
        if scan_complete:
            # hero name is also visible in upgraded screen so skip that case
            # ref[rr\assets\test_images\cards14.png]
            # when we have captain only, there is no next button
            # ref[rr\assets\test_images\cards17.png]
            # owned heroes are scanned
            logger.info("Hero scan complete.")
            session.scan_heroes = False
            click_on_rect(ws, state.close_buttons[0][0])
            time.sleep(1)
            logger.info("Navigating to perks...")
            click_on_rect(ws, RECTANGLES["perks"])
            return True

        # create a Card object with the current hero name
        card_obj = Card(unit_name=hero_name)
        session.heroes.add(card_obj)
        logger.info(f"{hero_name}")
        click_on_rect(ws, RECTANGLES["next_card"])
        return True
    return False
