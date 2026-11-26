"""app/gateway/rate_limiter.py — In-memory sliding window rate limiter per API key / team."""

from __future__ import annotations
import time
from collections import defaultdict
from typing import Dict, List, Tuple


class RateLimiter:
    """Sliding-window rate limiter ensuring teams do not exceed their allocated RPM."""

    def __init__(self):
        # Maps key_id -> list of float epoch timestamps
        self._requests: Dict[str, List[float]] = defaultdict(list)

    def check_rate_limit(self, identifier: str, max_rpm: int) -> Tuple[bool, int]:
        """Checks if the request is within rate limit.

        Returns:
            (is_allowed: bool, current_rpm: int)
        """
        now = time.time()
        window_start = now - 60.0

        # Prune timestamps older than 60 seconds
        self._requests[identifier] = [ts for ts in self._requests[identifier] if ts > window_start]

        current_count = len(self._requests[identifier])
        if current_count >= max_rpm:
            return False, current_count

        self._requests[identifier].append(now)
        return True, current_count + 1

    def reset(self):
        self._requests.clear()


global_rate_limiter = RateLimiter()
