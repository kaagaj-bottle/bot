import re
import time
from typing import Callable, cast

from typeguard import check_type

from rr import logger
from rr.action_args import ActionArgs
from rr.actions.handle_cards import find_card_name
from rr.actions.utils import send_legendries_count_to_manager
from rr.constants import CARDS, COLLECT_BUTTON_COLOR, START_EXPEDITION
from rr.controls.shortcuts_web import click_on_rect, click_on_text_with_color
from rr.events import DECK_BUILT_EVENT
from rr.labels import RECTANGLES, Rectangles
from rr.utils.best_deck import get_best_deck
from rr.utils.cards import next_card, prev_card
from rr.vision.texts import get_text_has_color
from rr.vision.types import Card, CardPreset


def handle_build_deck(
    action_args: ActionArgs,
    on_deck_change: Callable[[list[Card], list[CardPreset]], None],
):
    config = action_args.config
    web = action_args.web
    state = action_args.state
    session = action_args.session
    storage = action_args.storage
    ws = web.ws
    texts = state.texts
    """
    Handles deck building:
    - Scans cards in the current deck
    - Selects the best deck cards as the current deck
    - Ascends card talents and selects the best talents for cards after choosing the best deck
    """

    if state.is_talent_ascend_complete:
        # text on talent ascend screen are not consistent
        # using color-matching to detect
        # ref [rr\assets\test_images\cards11.png]
        logger.info("Card Talent Ascended.Pressing on screen...")
        click_on_rect(ws, RECTANGLES["card_info"])
        return True

    talents = [t for t in state.texts if "Talents" in t.value]
    info = [t for t in state.texts if "Info" in t.value]

    new_unit = [t for t in texts if "About the\nnew unit" in t.value]
    go = [t for t in texts if "Go" in t.value]
    if new_unit and go and state.get_is_modal():
        # this is a special case, not of card screen
        # this popup also contains word talent which messes
        # up with this script,
        # so this is haldled here
        # ref [rr\assets\test_images\festival_info.png]
        click_on_rect(ws, state.close_buttons[0][0])
        return True

    if not (
        (
            state.get_is_modal()
            and (state.get_is_text("Selected!") or state.get_is_text("Select"))
        )
        or state.get_is_card_screen()
        or talents
    ):
        return False

    if DECK_BUILT_EVENT.is_set():
        return False

    # get best deck
    best_deck = get_best_deck(session.cards)
    best_deck_cards = set([c.name for c in best_deck])

    # ascend and select best talent
    ascend = [
        t
        for t in state.texts
        if re.search(r"[‘]?Ascend", t.value)
        and get_text_has_color(state.img, t, COLLECT_BUTTON_COLOR)
    ]
    if state.get_is_modal() and session.ascend_talent:
        session.talents_selected = True
        if state.get_is_text("Selected!") or state.get_is_text("Select"):
            # navigate to card talent tab, if currently on card info
            click_on_rect(ws, RECTANGLES["card_talent_ascend"])
            return True

        if talents:
            if ascend:
                # card talent ascend is available
                # ref rr\assets\test_images\cards15.png
                click_on_rect(ws, ascend[0].rect)
                return True
            elif info:
                # when we click the first card in deck,
                # text "INFO" will appear in place of card's name in talent tab
                # ref [rr\assets\test_images\cards16.png]
                # and card name will start appering once we navigate to next card
                # so, go to next card, come to previous card and start scanning
                # scanning from next card will mess up deck sequence in app
                # ref rr\assets\test_images\cards15.png
                click_on_rect(ws, RECTANGLES["next_card"])
                time.sleep(0.2)
                click_on_rect(ws, RECTANGLES["prev_card"])
                return True
            else:
                # select the best talents for this card, if any
                current_card = find_card_name(texts)
                talent = next(
                    (c.talents for c in best_deck if c.name == current_card),
                    None,
                )
                if talent:
                    logger.info(f"pressing talent {talent} for card {current_card}")
                    for i, ch in enumerate(talent, start=1):
                        rect_key = cast(Rectangles, f"talent_{ch.lower()}{i}")
                        check_type(rect_key, Rectangles)
                        click_on_rect(ws, RECTANGLES[rect_key], delay=2)
                        time.sleep(0.2)

    # get current deck
    if session.scan_deck:
        if state.get_is_card_screen():
            nav_rect = state.get_nav_rect("cards")
            if nav_rect:
                logger.info("Navigating to top of card screen...")
                click_on_rect(ws, nav_rect)
            time.sleep(0.2)
            logger.info("Selecting first card of deck...")
            click_on_rect(ws, RECTANGLES["deck_card_1"])
            return True

        deck_card = find_card_name(texts)
        if any(deck_card == card.unit_name for card in session.current_deck):
            # if any card appear twice and
            # if there are 5 cards in deck, scan is complete
            if len(session.current_deck) == 5:
                logger.info(
                    "Current Deck:"
                    f" {', '.join([c.unit_name for c in session.current_deck])}"
                )
                storage.current_deck = session.current_deck
                storage.save()
                session.scan_deck = False
            else:
                logger.error("Deck data corrupted, Scanning deck again...")
                session.current_deck.clear()
                session.scan_deck = True
            click_on_rect(ws, state.close_buttons[0][0])
            return True
        if deck_card:
            # check for card upgrade
            upgrade = next(
                (
                    t
                    for t in texts
                    if t.value.startswith("Upgrade")
                    and get_text_has_color(state.img, t, COLLECT_BUTTON_COLOR)
                ),
                None,
            )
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
                elif session.crit > 750 and deck_card != "hunter":
                    logger.error(f"Crit > 750, skipping upgrade for {deck_card}.")
                elif CARDS[deck_card]:
                    logger.error("Legendary card cannot be upgraded.")
                else:
                    error = False

                # deselect if error else level up card
                if not error:
                    logger.info("Upgrading Deck Card.")
                    click_on_rect(ws, upgrade.rect)
                    time.sleep(0.5)
                    return True
            card_obj = Card(unit_name=deck_card)
            session.current_deck.append(card_obj)
            click_on_rect(ws, RECTANGLES["next_card"])
            return True
        logger.info("Deck card not detected.")
        return False

    # if current deck and best deck are same, deck building is complete
    if best_deck_cards == set([c.unit_name for c in session.current_deck]):
        if config.ascend_talents and not session.talents_selected:
            # best deck is selected, now ascending and selecting talents of cards in best deck
            logger.info("Selected best deck.Now selecting their talents...")
            session.scan_deck = True
            session.current_deck.clear()
            session.ascend_talent = True
        else:
            # best deck is selected with talents ascended and best talents selected
            logger.info("Selected best deck with talents.")
            storage.card_scanned_account_id = session.account_id
            DECK_BUILT_EVENT.set()
            session.ascend_talent = False
            on_deck_change(session.current_deck, best_deck)
            if not config.disable_analytics:
                send_legendries_count_to_manager(action_args)
            # move to hero tab
            click_on_rect(ws, RECTANGLES["hero"])
        return True

    # replace card screen
    replace = [t for t in state.texts if t.value.startswith("Select a card to replace")]
    if replace:
        try:
            # Find first card in current deck not part of best deck
            i, name = next(
                (i, c.unit_name)
                for i, c in enumerate(session.current_deck)
                if c.unit_name not in best_deck_cards
            )
        except StopIteration:
            logger.error("Can't find card to replace. Aborting...")
            return True

        logger.info(f"Replacing card {name}...")
        logger.info("Done.")
        key = cast(Rectangles, f"deck_card_{i + 1}")
        check_type(key, Rectangles)
        click_on_rect(ws, RECTANGLES[key])
        session.current_deck.clear()  # Clear current deck cache after replacement
        session.scan_deck = True
        return True

    # select card step 1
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
        logger.info("Selecting first card...")
        click_on_rect(ws, RECTANGLES["first_card"], delay=25)
        return True

    current_card = find_card_name(texts)
    # find which cards from the best deck are missing in the current deck
    missing_cards = [
        c.name
        for c in best_deck
        if c.name not in [u.unit_name for u in session.current_deck]
    ]

    if missing_cards:
        # if we have some cards from best deck missing in current deck
        target_card = missing_cards[0]
        logger.info(f"Adding card {target_card} to deck...")
        if target_card == current_card:
            # if we are in the card screen that we want to replace, select it
            select = [t for t in texts if t.value == "Select"]
            if select:
                logger.info(f"Selecting card {current_card}...")
                click_on_text_with_color(ws, select, state.img, START_EXPEDITION, 25)
                return True

        if current_card is not None:
            # find positions of current and target cards to navigate
            current_idx = next(
                (i for i, c in enumerate(session.cards) if c.unit_name == current_card),
                -1,
            )

            target_idx = next(
                (i for i, c in enumerate(session.cards) if c.unit_name == target_card),
                None,
            )
            if target_idx is None:
                session.scan_complete = False
                session.cards.clear()
                session.legendary_cards_count = 0
                logger.info("Cards not fully scanned. Scanning cards again...")
                if state.close_buttons:
                    click_on_rect(ws, state.close_buttons[-1][0])
                return True

            diff = target_idx - current_idx
            if diff > 0:
                next_card(ws, diff)
                time.sleep(1)
                return True
            else:
                prev_card(ws, diff)
                time.sleep(1)
                return True
        else:
            # if current card unknown, skip to next card and try again later
            logger.warning(
                "Current Card is unknown. Determining position from next card..."
            )
            click_on_rect(ws, RECTANGLES["next_card"])
            return True

    return False
