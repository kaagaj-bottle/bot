from typing_extensions import TypedDict


class CoreApiPartialUpdateAccountParams(TypedDict):
    id: int


class CoreApiRetrieveServerParams(TypedDict):
    id: int


class CoreApiAssignAccountsParams(TypedDict):
    id: int


class CoreApiPartialUpdateWorkerParams(TypedDict):
    id: int


class CoreApiRequestAccountParams(TypedDict):
    id: int
