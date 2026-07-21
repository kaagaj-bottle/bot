class RRActionError(Exception):
    pass


class InvalidCredentials(RRActionError):
    pass


class LoginError(RRActionError):
    pass


class MagicBellsError(RRActionError):
    pass


class BrowserConfigError(RRActionError):
    """brave browser settings not updated."""

    pass


class DialogError(RRActionError):
    pass
