"""Sliding-window rate limiter.

Each key may spend at most `limit` units in any window of `window` seconds.
A call made at time t stops counting at t + window. The clock is injected so
callers control time; it defaults to time.monotonic.
"""
import time
from collections import defaultdict, deque


class _Window:
    """Call times of one key, oldest first."""

    __slots__ = ("times",)

    def __init__(self):
        self.times = deque()

    def drop_until(self, cutoff):
        times = self.times
        while times and times[0] <= cutoff:
            times.popleft()
        return len(times)


class RateLimiter:
    def __init__(self, limit, window, clock=time.monotonic):
        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
            raise ValueError(f"limit must be a positive int, got {limit!r}")
        if window <= 0:
            raise ValueError(f"window must be positive, got {window!r}")
        self.__state = (limit, window, clock)
        self.__windows = defaultdict(_Window)

    def __used(self, key):
        limit, window, clock = self.__state
        now = clock()
        win = self.__windows[key]
        return win, win.drop_until(now - window), now

    def reset(self, key=None):
        """Forget the history of key, or of every key when key is None."""
        if key is not None:
            self.__windows.pop(key, None)
            return
        self.__windows.clear()

    def remaining(self, key):
        """Units key may still spend in the current window."""
        _, used, _ = self.__used(key)
        return self.__state[0] - used

    def retry_after(self, key):
        """Seconds until key may spend one unit; 0.0 if it may now."""
        win, used, now = self.__used(key)
        if used >= self.__state[0]:
            return win.times[0] + self.__state[1] - now
        return 0.0

    def allow(self, key, cost=1):
        """Spend cost units for key and return True, or return False if that
        would exceed the limit. A refused call spends nothing.

        Raises ValueError if cost is not a positive int or exceeds the limit,
        since such a call could never be allowed.
        """
        limit = self.__state[0]
        if not isinstance(cost, int) or isinstance(cost, bool) or cost < 1:
            raise ValueError(f"cost must be a positive int, got {cost!r}")
        if cost > limit:
            raise ValueError(f"cost {cost} exceeds limit {limit}")
        win, used, now = self.__used(key)
        if used + cost <= limit:
            win.times.extend([now] * cost)
            return True
        return False
