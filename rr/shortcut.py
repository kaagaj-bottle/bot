import os
from argparse import ArgumentParser

import win32com.client

from rr.constants import ASSETS_DIR, HOME
from rr.utils.anydesk import get_anydesk_alias


def create_worker_shortcuts(desktop_path: str, server: str, count: int) -> None:
    # Create individual worker shortcuts.
    for i in range(1, count + 1):
        path = os.path.join(desktop_path, f"Rush Royale Bot {i}.lnk")
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(path)
        shortcut.Targetpath = "pythonw"
        shortcut.Arguments = f"-m rr {server} {i}"
        shortcut.IconLocation = str(ASSETS_DIR / "favicon.ico")
        shortcut.save()
        print(f"Created: Rush Royale Bot {i}.lnk")


def create_updater_shortcut(desktop_path: str) -> None:
    # Create updater shortcut
    path = os.path.join(desktop_path, "Updater.lnk")
    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(path)
    shortcut.Targetpath = "pkg-updater"
    shortcut.Arguments = (
        "--extra-index-url https://static.sandbox.com.np rush-royale-bot"
    )
    shortcut.IconLocation = str(ASSETS_DIR / "favicon.ico")
    shortcut.save()
    print("Created: Updater.lnk")


def create_gui_shortcut(desktop_path: str) -> None:
    # Create GUI shortcut.
    path = os.path.join(desktop_path, "Gui.lnk")
    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(path)
    shortcut.Targetpath = "pythonw"
    shortcut.Arguments = "-m rr.wm_gui"
    shortcut.IconLocation = str(ASSETS_DIR / "favicon.ico")
    shortcut.save()
    print("Created: Gui.lnk")


def create_start_all_shortcut(desktop_path: str, server: str, count: int) -> None:
    # Create Start All shortcut that runs workers, gui and updater.
    path = os.path.join(desktop_path, "Start All.lnk")
    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(path)
    shortcut.Targetpath = "pythonw"
    shortcut.Arguments = f"-m rr.start_all --server {server} --count {count}"
    shortcut.IconLocation = str(ASSETS_DIR / "favicon.ico")
    shortcut.save()
    print("Created: Start All.lnk")


def main() -> None:
    parser = ArgumentParser(
        description="Create all Rush Royale shortcuts (workers, GUI, updater, and Start All)"
    )
    parser.add_argument(
        "--count", type=int, default=8, help="Number of worker shortcuts to create"
    )
    parser.add_argument("--server", help="Name of the server")
    args = parser.parse_args()

    if args.server is None:
        args.server = get_anydesk_alias()

    desktop_path = os.path.join(HOME, "Desktop")

    print(f"Creating shortcuts for server: {args.server}\n")
    create_worker_shortcuts(desktop_path, args.server, args.count)
    create_updater_shortcut(desktop_path)
    create_gui_shortcut(desktop_path)
    create_start_all_shortcut(desktop_path, args.server, args.count)
    print("All shortcuts created successfully!")


if __name__ == "__main__":
    main()
