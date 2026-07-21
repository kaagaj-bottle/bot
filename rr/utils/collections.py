import time
from collections import deque

from pydantic_core import core_schema


class teque(deque[float]):
    """
    teque is short for time deque

    usage:
    >>> q = teque(maxlen=50)
    >>> q.add()
    >>> q.add()
    >>> q.exceeds(2, 5)
    True
    """

    def add(self):
        self.append(time.time())

    def exceeds(self, limit: int, interval: float):
        count = 0
        start = time.time()
        for t in reversed(self):
            elapsed = start - t
            if elapsed > interval:
                break
            count += 1
        return count >= limit


class tfloat(float):
    """
    tfloat is short for time float

    usage:
    >>> import time
    >>> from rr.utils.collections import tfloat
    >>> t = tfloat.now()
    >>> t.get_is_expired(5)
    False
    >>> time.sleep(5)
    >>> t.get_is_expired(5)
    True
    """

    def get_is_expired(self, timeout: float):
        elapsed = time.time() - self
        return elapsed > timeout

    def __new__(cls, value: float | None = None):
        value = -1 if value is None else value
        return super().__new__(cls, value)

    @classmethod
    def now(cls):
        return cls(time.time())

    @classmethod
    def __get_pydantic_core_schema__(cls, *args: ...):
        return core_schema.float_schema()
