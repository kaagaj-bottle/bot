import importlib.metadata


def get_version():
    try:
        return importlib.metadata.version("rush-royale-bot")
    except importlib.metadata.PackageNotFoundError:
        return "404"
