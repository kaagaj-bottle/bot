from websocket import WebSocket

from rr.constants import CARDS, HERO_NAMES, deck_codes, decks
from rr.controls.shortcuts_web import click_on_rect
from rr.labels import RECTANGLES
from rr.vision.types import Text


def find_card_name(texts: list[Text], hero: bool = False) -> str | None:
    """
    match text against card names by checking if all parts of a  card_name
    (like "portal_keeper") are present as separate words in the text.
    """
    ocr_corrections = {
        "day": "jay",
        "mecromancer": "necromancer",
        "sharpsheoter": "sharpshooter",
        "demonolegist": "demonologist",
        "pheenix": "phoenix",
    }

    words = set()
    for t in texts:
        for w in t.value.replace("\n", " ").strip().lower().split():
            words.add(ocr_corrections.get(w, w))

    card_names = HERO_NAMES if hero else CARDS

    for name in card_names:
        parts = name.lower().split("_")
        if all(part in words for part in parts):
            return name

    return None


def next_card(ws: WebSocket, n: int):
    for _ in range(n):
        click_on_rect(ws, RECTANGLES["next_card"])


def prev_card(ws: WebSocket, n: int):
    for _ in range(abs(n)):
        click_on_rect(ws, RECTANGLES["prev_card"])


def get_deck_code(current_deck: list[str]) -> str:
    """
    returns the deck code for the given list of card names, or "Custom" if not found.
    """
    current_names = set(current_deck)
    for idx, (_, configured_deck) in enumerate(decks):
        configured_names = {card[0] for card in configured_deck}
        if configured_names == current_names:
            return deck_codes[idx]
    return "Custom"
