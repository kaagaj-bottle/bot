class RRVisionError(Exception):
    pass


class TemplateNotFound(RRVisionError):
    pass


class BadResolutionError(RRVisionError):
    pass


class NoMatchingTemplateError(RRVisionError):
    pass
