from argparse import ArgumentParser

from rr import logger
from rr.rr_manager.helper import Manager
from rr.rr_manager.responses import AccountSchema, ServerSchema
from rr.utils.anydesk import get_anydesk_alias


def main():
    parser = ArgumentParser(description=("Assigning n accounts from manager."))
    manager = Manager()

    parser.add_argument("--server_name", help="Name of the server")

    parser.add_argument(
        "--count",
        type=int,
        default=80,
        help="Number of accounts to assign from manager to this server",
    )
    args = parser.parse_args()
    if args.server_name is None:
        args.server_name = get_anydesk_alias()

    if args.count < 1:
        logger.error("Count must at least be 1.")
        return

    server: ServerSchema = manager.get_or_create_server(args.server_name)

    accounts: list[AccountSchema] = manager.get_or_assign_accounts(
        server["id"] or -1, args.count
    )
    for account in accounts:
        logger.info(f"{account['email']} assigned to server {server['name']}")


if __name__ == "__main__":
    main()
