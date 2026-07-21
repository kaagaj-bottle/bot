class RRError(Exception):
    pass


class ManagerError(RRError):
    pass


class AccountNotAvailable(ManagerError):
    pass


class WorkerNotFound(ManagerError):
    pass


class ServerNotFound(ManagerError):
    pass


class ExistingProcessFound(RRError):
    pass


class BotExit(RRError):
    pass


class TwoCaptchaError(RRError):
    pass


class InsufficientAccounts(RRError):
    pass


class PlaywrightSessionNotConfigured(RRError):
    pass


class BrowserRestartRequired(RRError):
    pass
