from cachetools import TTLCache

# TODO: move timers to memory
BUILD_DECK_TIMER = TTLCache[str, bool](maxsize=1, ttl=60)
