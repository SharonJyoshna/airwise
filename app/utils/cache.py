"""Tiny in-memory cache with per-entry expiry."""
import time


class TTLCache:
    def __init__(self, ttl_seconds, clock=time.time):
        self._ttl = ttl_seconds
        self._clock = clock
        self._store = {}

    def get(self, key):
        entry = self._store.get(key)
        if entry is None:
            return None
        stored_at, value = entry
        if self._clock() - stored_at >= self._ttl:
            del self._store[key]
            return None
        return value

    def set(self, key, value):
        self._store[key] = (self._clock(), value)
