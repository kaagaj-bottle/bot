class WindowError(Exception):
    pass


class WindowNotFoundError(WindowError):
    pass


class ChromeLegacyWindowNotFoundError(WindowError):
    pass
