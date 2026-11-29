"""Sliding-window rate limiter keyed by client id."""
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, limit, window_seconds, clock=time.time):
        self._limit = limit
        self._window = window_seconds
        self._clock = clock
        self._hits = defaultdict(deque)

    def allow(self, key):
        """Record a hit and return True if the client is under its limit."""
        now = self._clock()
        hits = self._hits[key]
        while hits and now - hits[0] >= self._window:
            hits.popleft()
        if len(hits) >= self._limit:
            return False
        hits.append(now)
        return True
