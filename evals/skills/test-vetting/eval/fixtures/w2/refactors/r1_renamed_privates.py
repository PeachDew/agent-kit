"""Sliding-window rate limiter.

Each key may spend at most `limit` units in any window of `window` seconds.
A call made at time t stops counting at t + window. The clock is injected so
callers control time; it defaults to time.monotonic.
"""
import time
from collections import deque


class RateLimiter:
    def __init__(self, limit, window, clock=time.monotonic):
        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
            raise ValueError(f"limit must be a positive int, got {limit!r}")
        if window <= 0:
            raise ValueError(f"window must be positive, got {window!r}")
        self._max_units = limit
        self._period = window
        self._now = clock
        self._calls = {}  # key -> deque of call times, oldest first

    def allow(self, key, cost=1):
        """Spend cost units for key and return True, or return False if that
        would exceed the limit. A refused call spends nothing.

        Raises ValueError if cost is not a positive int or exceeds the limit,
        since such a call could never be allowed.
        """
        if not isinstance(cost, int) or isinstance(cost, bool) or cost < 1:
            raise ValueError(f"cost must be a positive int, got {cost!r}")
        if cost > self._max_units:
            raise ValueError(f"cost {cost} exceeds limit {self._max_units}")
        now = self._now()
        hits = self._expire(key, now)
        if len(hits) + cost > self._max_units:
            return False
        hits.extend([now] * cost)
        return True

    def remaining(self, key):
        """Units key may still spend in the current window."""
        return self._max_units - len(self._expire(key, self._now()))

    def retry_after(self, key):
        """Seconds until key may spend one unit; 0.0 if it may now."""
        now = self._now()
        hits = self._expire(key, now)
        if len(hits) < self._max_units:
            return 0.0
        return hits[0] + self._period - now

    def reset(self, key=None):
        """Forget the history of key, or of every key when key is None."""
        if key is None:
            self._calls.clear()
        else:
            self._calls.pop(key, None)

    def _expire(self, key, now):
        hits = self._calls.setdefault(key, deque())
        cutoff = now - self._period
        while hits and hits[0] <= cutoff:
            hits.popleft()
        return hits
