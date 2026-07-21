from functools import wraps
from random import randint
from typing import Callable, Iterable, ParamSpec, Type, TypeVar

from rr import logger
from rr.events import wait

P = ParamSpec("P")
RT = TypeVar("RT")


def get_expo_backoff(
    base: int, attempts: int = 1, cap: int = 100_000_000, jitter: bool = True
):
    """
    Returns a backoff value https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/
    :param base: The time to sleep in the first attempt.
    :param attempts: The number of attempts that have already been made.
    :param cap: The maximum value that can be returned.
    :param jitter: Whether or not to apply jitter to the returned value.
    """
    # Full jitter formula
    # https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/
    if jitter:
        return randint(base, min(cap, base * 2 ** (attempts - 1)))
    else:
        return min(cap, base * 2 ** (attempts - 1))


def expo_backoff(exc: Iterable[Type[Exception]]):
    def decorator(func: Callable[P, RT]) -> Callable[P, RT]:
        @wraps(func)
        def wrapped(*args: P.args, **kwargs: P.kwargs) -> RT:
            attempts = 0
            while True:
                try:
                    attempts += 1
                    return func(*args, **kwargs)
                except tuple(exc) as e:
                    logger.negative(str(e))
                    backoff = get_expo_backoff(10, attempts, 3600)
                    logger.negative(f"Sleeping for {backoff}s...")
                    wait(backoff)

        return wrapped

    return decorator
