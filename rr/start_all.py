import subprocess
import sys
import time
from argparse import ArgumentParser


def main() -> None:
    parser = ArgumentParser(
        description="Start all Rush Royale workers, GUI, and updater"
    )
    parser.add_argument("--server", required=True, help="Name of the server")
    parser.add_argument("--count", type=int, default=8, help="Number of workers")
    args = parser.parse_args()
    for i in range(1, args.count + 1):
        cmd = [sys.executable, "-m", "rr", args.server, str(i)]
        subprocess.Popen(cmd)
        time.sleep(0.2)

    cmd = [sys.executable, "-m", "rr.wm_gui"]
    subprocess.Popen(cmd)

    cmd = [
        "pkg-updater",
        "--extra-index-url",
        "https://static.sandbox.com.np",
        "rush-royale-bot",
    ]
    subprocess.Popen(cmd)
    time.sleep(1)


if __name__ == "__main__":
    main()
