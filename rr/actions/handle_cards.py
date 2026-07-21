import time

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import CARDS, COLLECT_BUTTON_COLOR
from rr.controls.shortcuts_web import click_on_rect
from rr.labels import RECTANGLES
from rr.utils.best_deck import get_best_deck
from rr.utils.cards import find_card_name
from rr.vision.texts import get_text_has_color
from rr.vision.types import Card


def handle_scan_cards(action_args: ActionArgs):
    config = action_args.config
    state = action_args.state
    session = action_args.session
    ws = action_args.web.ws
    texts = action_args.state.texts
    img = action_args.state.img
    if session.scan_complete:
        return False

    # On cards screen, select info or upgrade button
    if state.get_is_card_screen():
        nav_rect = state.get_nav_rect("cards")
        if not state.get_is_card_screen_top():
            if nav_rect:
                click_on_rect(ws, nav_rect)
                return True

        if state.selected_cards:
            card = state.selected_cards[0]
            if card.level_up_rect != (-1, -1, -1, -1):
                click_on_rect(ws, card.level_up_rect)
            elif card.info_rect != (-1, -1, -1, -1):
                click_on_rect(ws, card.info_rect)
            else:
                logger.warning("No valid info or upgrade button found for this card.")
                if nav_rect:
                    click_on_rect(ws, nav_rect)
            return True
        # select first card on cards screen
        nav_rect = state.get_nav_rect("cards")
        if nav_rect:
            logger.info("Navigating to top of card screen...")
            click_on_rect(ws, nav_rect)
        time.sleep(0.2)
        logger.info("Selecting first card...")
        click_on_rect(ws, RECTANGLES["first_card"], delay=25)
        return True

    if not (
        state.get_is_modal()
        and (state.get_is_text("Selected!") or state.get_is_text("Select"))
    ):
        # return if not inside card info screen
        return False

    # check for card upgrade
    upgrade = next(
        (
            t
            for t in texts
            if t.value.startswith("Upgrade")
            and get_text_has_color(img, t, COLLECT_BUTTON_COLOR)
        ),
        None,
    )

    card_name = find_card_name(texts)
    # now proceed with card name detection
    if not card_name or card_name not in CARDS:
        # card not found in CARDS defined in constants.py
        logger.negative("No card found.")
        click_on_rect(ws, RECTANGLES["next_card"])
        return True

    if upgrade and config.upgrade_cards and state.get_is_modal():
        # upgrade card if upgrade button is green and we have enough gold to upgrade
        cost = state.get_card_upgrade_cost()
        reserve = config.reserve_gold

        # check errors
        error = True
        if state.gold < 0:
            logger.error("Gold detection issue.")
        elif cost < 0:
            logger.error("Can not afford card upgrade.")
        elif state.gold - cost < reserve:
            logger.error("Can not afford card upgrade.")
            logger.error(f"gold={state.gold},cost={cost},reserve={reserve}")
        elif session.crit <= 0:
            logger.error("Crit value is not valid, cannot upgrade card.")
        elif session.crit > 750 and card_name != "hunter":
            logger.error(f"Crit > 750, skipping upgrade for {card_name}.")
        elif card_name in CARDS and CARDS[card_name]:
            logger.error("Legendary card cannot be upgraded.")
        else:
            error = False

        # deselect if error else level up card
        if not error:
            logger.info("Upgrading Card.")
            click_on_rect(ws, upgrade.rect)
            time.sleep(0.5)  # to avoid scanning of same card twice
            return True

    if any(card_name == c.unit_name for c in session.cards):
        # check for duplicate in session.found_card_names (by unit_name)
        click_on_rect(ws, state.close_buttons[0][0])
        logger.info("Card scan complete.")
        best_deck = get_best_deck(session.cards)
        logger.info(f"Best deck: {', '.join([c.name for c in best_deck])}")
        session.current_deck.clear()
        session.scan_deck = True
        session.scan_complete = True
        return True

    # create a Card object with the current card name
    card_obj = Card(unit_name=card_name)
    session.cards.append(card_obj)

    logger.info(f"{card_name}")
    if CARDS[card_name]:
        session.legendary_cards_count += state.cards_count
        logger.info(f"legendary_cards_count ={session.legendary_cards_count}")
    click_on_rect(ws, RECTANGLES["next_card"])
    return True
