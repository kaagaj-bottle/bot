import httpx
from httpx import HTTPError

from rr import logger
from rr.env import ENV
from rr.exceptions import AccountNotAvailable
from rr.rr_manager.client import APIClient
from rr.rr_manager.params import (
    CoreApiAssignAccountsParams,
    CoreApiRequestAccountParams,
    CoreApiRetrieveServerParams,
)
from rr.rr_manager.queries import CoreApiListServersQuery, CoreApiListWorkersQuery
from rr.rr_manager.requests import (
    AssignAccountsSchema,
    CreateServerSchema,
    CreateWorkerSchema,
)
from rr.rr_manager.responses import AccountSchema, ServerSchema
from rr.utils.backoff import expo_backoff


class TokenAuth(httpx.Auth):
    def __init__(self, token: str):
        self.token = token

    def auth_flow(self, request: httpx.Request):
        request.headers["Authorization"] = f"Bearer {self.token}"
        yield request


class Manager:
    def __init__(self):
        self.api_client = APIClient(
            base_url=ENV.MANAGER_URL, auth=TokenAuth(ENV.MANAGER_AUTH_TOKEN)
        )

    @expo_backoff([HTTPError])
    def get_app_settings(self):
        logger.info("Fetching settings from manager...")
        settings = self.api_client.core_api_retrieve_app_settings()
        logger.info(f"Successfully fetched: {settings=}")
        return settings

    @expo_backoff([HTTPError])
    def get_or_create_server(self, server_name: str) -> ServerSchema:
        logger.info("Fetching server by name...")
        _, servers = self.api_client.core_api_list_servers(
            query=CoreApiListServersQuery(name=server_name, limit=1, offset=0)
        )
        if servers["count"] > 0:
            logger.info("Success.")
            return servers["items"][0]

        logger.warning("Failed fetching server by name.")

        logger.info("Creating new server...")
        data = CreateServerSchema(name=server_name)
        _, server = self.api_client.core_api_create_server(data)
        logger.info("Success.")
        return server

    @expo_backoff([HTTPError])
    def get_or_assign_accounts(self, id: int, count: int):
        logger.info(f"Fetching {count} accounts...")

        _, server_accounts = self.api_client.core_api_retrieve_server(
            CoreApiRetrieveServerParams(id=id)
        )
        accounts = server_accounts["accounts"]

        if len(accounts) < count:
            logger.warning(f"Only {len(accounts)} assigned out of {count}...")
            unassigned_count = count - len(accounts)
            logger.info(f"Assigning {unassigned_count} more accounts...")

            data = AssignAccountsSchema(count=unassigned_count)
            self.api_client.core_api_assign_accounts(
                params=CoreApiAssignAccountsParams(id=id), body=data
            )

            logger.info(f"Fetching {count} accounts again...")
            _, server_accounts = self.api_client.core_api_retrieve_server(
                CoreApiRetrieveServerParams(id=id)
            )
            accounts = server_accounts["accounts"]

        logger.info("Success.")
        return accounts

    @expo_backoff([HTTPError])
    def get_or_create_worker(
        self,
        worker_name: str,
        server_id: int,
        limit: int = 100,
        offset: int = 0,
    ):
        logger.info(f"Fetching worker: {worker_name} for server_id: {server_id}...")
        _, worker_response = self.api_client.core_api_list_workers(
            query=CoreApiListWorkersQuery(
                name=worker_name,
                server_id=server_id,
                limit=limit,
                offset=offset,
            )
        )
        worker = worker_response["items"]

        if len(worker) < 1:
            logger.warning("Worker not found.")
            logger.info(f"Creating worker: {worker_name} for server_id: {server_id}")
            data = CreateWorkerSchema(name=worker_name, server_id=server_id)
            self.api_client.core_api_create_worker(data)

            logger.info(f"Fetching worker: {worker_name} for server_id: {server_id}...")
            _, worker_response = self.api_client.core_api_list_workers(
                query=CoreApiListWorkersQuery(
                    name=worker_name,
                    server_id=server_id,
                    limit=limit,
                    offset=offset,
                )
            )
            worker = worker_response["items"]

        return worker[0]

    @expo_backoff([HTTPError])
    def get_account(self, worker_id: int) -> AccountSchema:
        logger.info(f"Fetching account for worker_id: {worker_id}...")
        _, account = self.api_client.core_api_request_account(
            CoreApiRequestAccountParams(id=worker_id)
        )
        if not account:
            raise AccountNotAvailable

        return account

    @expo_backoff([HTTPError])
    def get_server(self, server_name: str) -> ServerSchema:
        logger.info("Fetching server by name...")
        _, servers = self.api_client.core_api_list_servers(
            query=CoreApiListServersQuery(name=server_name, limit=1, offset=0)
        )
        return servers["items"][0]

    @expo_backoff([HTTPError])
    def get_worker(
        self, worker_name: str, server_id: int, limit: int = 1, offset: int = 0
    ):
        logger.info(f"Fetching worker: {worker_name} for server_id: {server_id}...")
        _, worker_response = self.api_client.core_api_list_workers(
            query=CoreApiListWorkersQuery(
                name=worker_name,
                server_id=server_id,
                limit=limit,
                offset=offset,
            )
        )
        worker = worker_response["items"]
        return worker[0]
