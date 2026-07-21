import os
import re
from pathlib import Path

from build.__main__ import build_package


def main():
    """
    Updates pyproject version, packages a wheel and uploads to remote vps using scp
    """
    with open("pyproject.toml") as fp:
        data = fp.read()
        match = re.search(r'version = "([0-9]+\.[0-9]+\.[0-9]+)"', data)
        if match is not None:
            old_version: str = match.group(1)
            version = [int(i) for i in old_version.split(".")]
            version[-1] += 1
            new_version = ".".join([str(i) for i in version])
            data = data.replace(old_version, new_version)
        else:
            print("Version not found in pyproject.toml")
            return

    with open("pyproject.toml", "w") as fp:
        fp.write(data)

    # only building wheel for performance
    # disabling isolation makes the build faster
    pkgs = build_package(".", "dist", ["wheel"], isolation=False)
    for pkg in pkgs:
        path = Path("dist") / pkg
        os.system(f"scp {path} ubuntu@51.178.66.98:static/rush-royale-bot")


if __name__ == "__main__":
    main()
