from collections import deque
from threading import Lock
from time import monotonic


class SlidingWindowRateLimiter:
    def __init__(self, max_attempts: int, window_seconds: int) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._attempts: dict[str, deque[float]] = {}
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        now = monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            bucket = self._attempts.setdefault(key, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.max_attempts:
                return False
            bucket.append(now)
            if len(self._attempts) > 10000:
                stale_keys = [
                    stored_key
                    for stored_key, stored_bucket in self._attempts.items()
                    if not stored_bucket or stored_bucket[-1] <= cutoff
                ]
                for stale_key in stale_keys:
                    self._attempts.pop(stale_key, None)
            return True
