from typing_extensions import TypedDict


class AccountSchema(TypedDict):
    id: int
    account_id: str | None
    email: str
    password: str
    ip_address: str | None
    country: str | None
    assigned_server: int | None
    assigned_worker: int | None
    date_server_assigned: str | None
    date_worker_assigned: str | None
    play_duration: str
    winrate: float | str
    gold: int
    crystals: int
    trophies: int
    magic_dust: int
    crit: int
    magic_bells: int
    rune_keys: int
    essence: int
    fa_cores: int
    mc_cores: int
    ts_cores: int
    kl_cores: int
    dd_cores: int
    clan_coins: int
    season_pass_level: int | None
    perk_frgmnt: int
    date_last_played: str | None
    clan: str | None
    date_last_store_bells_collected: str | None
    legendary_card_count: int
    not_for_sale: bool
    is_purchased: bool
    date_purchased: str | None
    is_completed: bool
    date_completed: str | None
    is_g2g_offer_created: bool
    date_g2g_offer_created: str | None
    is_disabled: bool
    date_disabled: str | None
    disabled_by: str | None
    disabled_reason: str | None
    date_modified: str
    date_created: str
    screenshot: str | None
    export_metrics: bool


class PagedAccountSchema(TypedDict):
    items: list["AccountSchema"]
    count: int


class GenericSchema(TypedDict):
    detail: str


class CardSchema(TypedDict):
    id: int | None
    account: int
    name: str
    is_legendary: bool
    date_modified: str
    date_created: str


class PagedCardSchema(TypedDict):
    items: list["CardSchema"]
    count: int


class HeroSchema(TypedDict):
    id: int | None
    account: int
    name: str
    is_legendary: bool
    date_modified: str
    date_created: str


class PagedHeroSchema(TypedDict):
    items: list["HeroSchema"]
    count: int


class GameSchema(TypedDict):
    id: int | None
    account: int
    is_victory: bool
    mode: str
    shaman_merges: int | None
    deck: str | None
    date_modified: str
    date_created: str


class PagedServerSchema(TypedDict):
    items: list["ServerSchema"]
    count: int


class ServerSchema(TypedDict):
    id: int
    name: str
    date_modified: str
    date_created: str


class ServerSchemaWithAccounts(TypedDict):
    id: int
    name: str
    date_modified: str
    date_created: str
    accounts: list["AccountSchema"]


class PagedWorkerSchema(TypedDict):
    items: list["WorkerSchema"]
    count: int


class WorkerSchema(TypedDict):
    id: int
    name: str
    server: int
    date_modified: str
    date_created: str


class AppSettingsSchema(TypedDict):
    id: int
    sentry_dsn: str | None
    screenshot_ssh_host: str | None
    screenshot_ssh_user: str | None
    screenshot_ssh_pass: str | None
    two_captcha_key: str | None
    date_modified: str
    date_created: str
