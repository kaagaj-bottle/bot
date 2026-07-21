from rr.constants import decks
from rr.vision.types import Card, CardPreset, DeckPreset


def get_deck_presets() -> list[DeckPreset]:
    return [
        DeckPreset(
            cards=[
                CardPreset(
                    floor=floor,
                    name=card[0],
                    level_up=card[1],
                    ideal_count=card[2],
                    talents=card[3] if len(card) > 3 else None,
                )
                for card in card_data
            ]
        )
        for floor, card_data in decks
    ]


def get_best_deck(owned_cards: list[Card]) -> list[CardPreset]:
    decks = get_deck_presets()[::-1]
    for deck in decks:
        owned = set([c.unit_name for c in owned_cards])
        required = set([c.name for c in deck.cards])
        if required.issubset(owned):
            return deck.cards
    return decks[-1].cards
