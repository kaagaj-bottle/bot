from typing import NotRequired

from typing_extensions import TypedDict


class CoreApiListAccountsQuery(TypedDict):
    date_last_played: NotRequired[str | None]
    is_completed: NotRequired[bool | None]
    is_g2g_offer_created: NotRequired[bool | None]
    limit: NotRequired[int]
    offset: NotRequired[int]


class CoreApiListCardsQuery(TypedDict):
    account_id: NotRequired[int | None]
    limit: NotRequired[int]
    offset: NotRequired[int]


class CoreApiListHeroesQuery(TypedDict):
    account_id: NotRequired[int | None]
    limit: NotRequired[int]
    offset: NotRequired[int]


class CoreApiListServersQuery(TypedDict):
    name: NotRequired[str | None]
    limit: NotRequired[int]
    offset: NotRequired[int]


class CoreApiListWorkersQuery(TypedDict):
    name: NotRequired[str | None]
    server_id: NotRequired[int | None]
    limit: NotRequired[int]
    offset: NotRequired[int]
