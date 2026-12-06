"""Sliding-window rate limiter.

Each key may spend at most `limit` units in any window of `window` seconds.
A call made at time t stops counting at t + window. The clock is injected so
callers control time; it defaults to time.monotonic.
"""
import time
from bisect import bisect_right


def _positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


class RateLimiter:
    def __init__(self, limit, window, clock=time.monotonic):
        if not _positive_int(limit):
            raise ValueError(f"limit must be a positive int, got {limit!r}")
        if window <= 0:
            raise ValueError(f"window must be positive, got {window!r}")
        self._cap = limit
        self._span = window
        self._time = clock
        self._log = {}  # key -> sorted list of call times

    def _live(self, key, now):
        """Call times for key still inside the window ending at now."""
        times = self._log.get(key, [])
        times = times[bisect_right(times, now - self._span):]
        self._log[key] = times
        return times

    def allow(self, key, cost=1):
        """Spend cost units for key and return True, or return False if that
        would exceed the limit. A refused call spends nothing.

        Raises ValueError if cost is not a positive int or exceeds the limit,
        since such a call could never be allowed.
        """
        if not _positive_int(cost):
            raise ValueError(f"cost must be a positive int, got {cost!r}")
        if cost > self._cap:
            raise ValueError(f"cost {cost} exceeds limit {self._cap}")
        now = self._time()
        times = self._live(key, now)
        if self._cap - len(times) < cost:
            return False
        times += [now] * cost
        return True

    def remaining(self, key):
        """Units key may still spend in the current window."""
        return self._cap - len(self._live(key, self._time()))

    def retry_after(self, key):
        """Seconds until key may spend one unit; 0.0 if it may now."""
        now = self._time()
        times = self._live(key, now)
        return 0.0 if len(times) < self._cap else times[0] + self._span - now

    def reset(self, key=None):
        """Forget the history of key, or of every key when key is None."""
        if key is None:
            self._log = {}
        elif key in self._log:
            del self._log[key]
