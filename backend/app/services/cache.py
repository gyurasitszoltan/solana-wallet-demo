import time
from typing import Any


class Cache:
    def __init__(self):
        self._store: dict[str, tuple[Any, float]] = {}

    def get(self, key: str) -> Any | None:
        if key in self._store:
            data, expiry = self._store[key]
            if time.time() < expiry:
                return data
            del self._store[key]
        return None

    def set(self, key: str, value: Any, ttl_seconds: int = 30):
        self._store[key] = (value, time.time() + ttl_seconds)


cache = Cache()
