from typing import Literal, Sequence

from cv2 import DMatch, KeyPoint
from cv2.typing import MatLike
from pydantic import BaseModel

Rect = tuple[int, int, int, int]
NavItemChoices = Literal["store", "cards", "battle", "clan", "event"]
FeatureMatch = tuple[
    str, MatLike, Sequence[KeyPoint], MatLike, Sequence[KeyPoint], list[DMatch]
]


class Text(BaseModel):
    value: str
    rect: Rect


class Unit(BaseModel):
    value: str = "empty"
    score: float = -1
    rect: Rect = (-1, -1, -1, -1)
    rank: int = -1
    rank_score: float = -1
    variant: str = ""  # base, high archanist, with crystal, etc
    file_path: str = ""  # file path of matched unit asset
    cursed: bool = False
    cursed_score: float = -1
    is_blocked: bool = False


class HeroSpell(BaseModel):
    is_ready: bool = False
    rect: Rect = (-1, -1, -1, -1)


class UnitManaLevel(BaseModel):
    unit_name: str = "unknown"
    is_ready: bool = False
    level: int = -1
    rect: Rect = (-1, -1, -1, -1)
    mana_cost: int = -1


class Mana(BaseModel):
    value: int = -1
    rect: Rect = (-1, -1, -1, -1)


class ManaButton(BaseModel):
    is_ready: bool = False
    mana_cost: int = -1
    rect: Rect = (-1, -1, -1, -1)


class Card(BaseModel):
    unit_name: str = "unknown"
    is_locked: bool = False
    is_level_up: bool = False
    is_tick_mark: bool = False
    is_talent_ascend: bool = False
    score: float = -1
    rect: Rect = (-1, -1, -1, -1)
    # rect of level up button
    level_up_rect: Rect = (-1, -1, -1, -1)
    select_rect: Rect = (-1, -1, -1, -1)
    # rect of cards's info button
    info_rect: Rect = (-1, -1, -1, -1)

    class Config:
        frozen = True


class NavItem(BaseModel):
    name: NavItemChoices = "battle"
    selected: bool = False
    rect: Rect = (-1, -1, -1, -1)


class CardPreset(BaseModel):
    floor: int
    name: str = "unknown"
    level_up: bool = False
    ideal_count: int = 0
    talents: str | None = None


class DeckPreset(BaseModel):
    cards: list[CardPreset] = []


class StoreCard(BaseModel):
    rect: Rect = (-1, -1, -1, -1)
    currency: str = ""
    unit_name: str = ""
    value: int = -1
    is_active: bool = False
    is_gift: bool = False
    is_unit: bool = False


class Wave(BaseModel):
    progress: float = -1
    rect: Rect = (-1, -1, -1, -1)


class FactionCores(BaseModel):
    fa: int = -1
    mc: int = -1
    ts: int = -1
    kl: int = -1
    dd: int = -1
