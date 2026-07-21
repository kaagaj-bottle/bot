from threading import TIMEOUT_MAX, Condition, Event

from rr.exceptions import BotExit

EXIT_EVENT = Event()
START_EVENT = Event()
WAKE_UP_CONDITION = Condition()
DECK_BUILT_EVENT = Event()


def pause():
    # wait if the bot is paused
    # raises BotExit on exit event
    while not START_EVENT.is_set() and not EXIT_EVENT.is_set():
        with WAKE_UP_CONDITION:
            WAKE_UP_CONDITION.wait()
    if EXIT_EVENT.is_set():
        raise BotExit


def raise_on_exit():
    if EXIT_EVENT.is_set():
        raise BotExit


def wait(duration: float):
    # waits for a duration
    # raises BotExit on exit event
    duration = min(duration, TIMEOUT_MAX)
    if not EXIT_EVENT.is_set():
        with WAKE_UP_CONDITION:
            WAKE_UP_CONDITION.wait(duration)
    if EXIT_EVENT.is_set():
        raise BotExit
