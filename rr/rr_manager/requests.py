from typing import Literal, NotRequired

from typing_extensions import TypedDict


class PartialUpdateAccountSchema(TypedDict):
    cards: NotRequired[list["CardInputSchema"] | None]
    heroes: NotRequired[list[str] | None]
    account_id: NotRequired[str | None]
    password: NotRequired[str | None]
    ip_address: NotRequired[str | None]
    country: NotRequired[str | None]
    assigned_server_id: NotRequired[int | None]
    assigned_worker_id: NotRequired[int | None]
    date_server_assigned: NotRequired[str | None]
    date_worker_assigned: NotRequired[str | None]
    play_duration: NotRequired[str | None]
    winrate: NotRequired[float | str | None]
    gold: NotRequired[int | None]
    crystals: NotRequired[int | None]
    trophies: NotRequired[int | None]
    magic_dust: NotRequired[int | None]
    crit: NotRequired[int | None]
    magic_bells: NotRequired[int | None]
    rune_keys: NotRequired[int | None]
    essence: NotRequired[int | None]
    fa_cores: NotRequired[int | None]
    mc_cores: NotRequired[int | None]
    ts_cores: NotRequired[int | None]
    kl_cores: NotRequired[int | None]
    dd_cores: NotRequired[int | None]
    clan_coins: NotRequired[int | None]
    season_pass_level: NotRequired[int | None]
    perk_frgmnt: NotRequired[int | None]
    date_last_played: NotRequired[str | None]
    clan: NotRequired[str | None]
    date_last_store_bells_collected: NotRequired[str | None]
    legendary_card_count: NotRequired[int | None]
    not_for_sale: NotRequired[bool | None]
    is_purchased: NotRequired[bool | None]
    date_purchased: NotRequired[str | None]
    is_completed: NotRequired[bool | None]
    date_completed: NotRequired[str | None]
    is_g2g_offer_created: NotRequired[bool | None]
    date_g2g_offer_created: NotRequired[str | None]
    is_disabled: NotRequired[bool | None]
    date_disabled: NotRequired[str | None]
    disabled_by: NotRequired[str | None]
    disabled_reason: NotRequired[str | None]
    screenshot: NotRequired[str | None]
    export_metrics: NotRequired[bool | None]


class CreateGameSchema(TypedDict):
    account_id: int
    is_victory: bool
    mode: "GameModeChoices"
    shaman_merges: int
    deck: str


GameModeChoices = Literal[
    "PVP",
    "PVE",
]


class CreateServerSchema(TypedDict):
    name: str


class AssignAccountsSchema(TypedDict):
    count: int


class CreateWorkerSchema(TypedDict):
    name: str
    server_id: int


class PartialUpdateWorkerSchema(TypedDict):
    name: NotRequired[str | None]
    server_id: NotRequired[int | None]
    date_last_played: NotRequired[str | None]


class CardInputSchema(TypedDict):
    name: str
    is_legendary: bool
