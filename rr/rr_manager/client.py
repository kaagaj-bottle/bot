from typing import Any
from urllib.parse import urlencode

import httpx

from . import params, queries, requests, responses


class APIClient(httpx.Client):
    def core_api_list_accounts(
        self, query: queries.CoreApiListAccountsQuery | None = None, **kwargs: Any
    ) -> tuple[httpx.Response, responses.PagedAccountSchema]:
        url = "/api/v1/accounts/"
        if query:
            url += "?" + urlencode(query)
        res = self.request("get", url, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_partial_update_account(
        self,
        params: params.CoreApiPartialUpdateAccountParams,
        body: requests.PartialUpdateAccountSchema,
        **kwargs: Any,
    ) -> tuple[httpx.Response, responses.GenericSchema]:
        url = "/api/v1/accounts/{id}/"
        url = url.format(**params)
        res = self.request("patch", url, json=body, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_list_cards(
        self, query: queries.CoreApiListCardsQuery | None = None, **kwargs: Any
    ) -> tuple[httpx.Response, responses.PagedCardSchema]:
        url = "/api/v1/cards/"
        if query:
            url += "?" + urlencode(query)
        res = self.request("get", url, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_list_heroes(
        self, query: queries.CoreApiListHeroesQuery | None = None, **kwargs: Any
    ) -> tuple[httpx.Response, responses.PagedHeroSchema]:
        url = "/api/v1/heroes/"
        if query:
            url += "?" + urlencode(query)
        res = self.request("get", url, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_create_game(
        self, body: requests.CreateGameSchema, **kwargs: Any
    ) -> tuple[httpx.Response, responses.GameSchema]:
        url = "/api/v1/games/"
        res = self.request("post", url, json=body, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_list_servers(
        self, query: queries.CoreApiListServersQuery | None = None, **kwargs: Any
    ) -> tuple[httpx.Response, responses.PagedServerSchema]:
        url = "/api/v1/servers/"
        if query:
            url += "?" + urlencode(query)
        res = self.request("get", url, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_create_server(
        self, body: requests.CreateServerSchema, **kwargs: Any
    ) -> tuple[httpx.Response, responses.ServerSchema]:
        url = "/api/v1/servers/"
        res = self.request("post", url, json=body, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_retrieve_server(
        self, params: params.CoreApiRetrieveServerParams, **kwargs: Any
    ) -> tuple[httpx.Response, responses.ServerSchemaWithAccounts]:
        url = "/api/v1/servers/{id}/"
        url = url.format(**params)
        res = self.request("get", url, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_assign_accounts(
        self,
        params: params.CoreApiAssignAccountsParams,
        body: requests.AssignAccountsSchema,
        **kwargs: Any,
    ) -> tuple[httpx.Response, responses.GenericSchema]:
        url = "/api/v1/servers/{id}/assign-accounts/"
        url = url.format(**params)
        res = self.request("post", url, json=body, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_list_workers(
        self, query: queries.CoreApiListWorkersQuery | None = None, **kwargs: Any
    ) -> tuple[httpx.Response, responses.PagedWorkerSchema]:
        url = "/api/v1/workers/"
        if query:
            url += "?" + urlencode(query)
        res = self.request("get", url, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_create_worker(
        self, body: requests.CreateWorkerSchema, **kwargs: Any
    ) -> tuple[httpx.Response, responses.WorkerSchema]:
        url = "/api/v1/workers/"
        res = self.request("post", url, json=body, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_partial_update_worker(
        self,
        params: params.CoreApiPartialUpdateWorkerParams,
        body: requests.PartialUpdateWorkerSchema,
        **kwargs: Any,
    ) -> tuple[httpx.Response, responses.GenericSchema]:
        url = "/api/v1/workers/{id}/"
        url = url.format(**params)
        res = self.request("patch", url, json=body, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_request_account(
        self, params: params.CoreApiRequestAccountParams, **kwargs: Any
    ) -> tuple[httpx.Response, responses.AccountSchema]:
        url = "/api/v1/workers/{id}/request-account/"
        url = url.format(**params)
        res = self.request("post", url, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_retrieve_app_settings(
        self, **kwargs: Any
    ) -> tuple[httpx.Response, responses.AppSettingsSchema]:
        url = "/api/v1/app-settings/"
        res = self.request("get", url, **kwargs)
        res.raise_for_status()
        return res, res.json()

    def core_api_retrieve_metrics(
        self, **kwargs: Any
    ) -> tuple[httpx.Response, responses.GenericSchema]:
        url = "/api/v1/metrics/"
        res = self.request("get", url, **kwargs)
        res.raise_for_status()
        return res, res.json()
