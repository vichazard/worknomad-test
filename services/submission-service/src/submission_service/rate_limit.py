import time
from collections import defaultdict, deque
from collections.abc import Callable
from threading import Lock

from fastapi import HTTPException, status

from submission_service.config import settings

_buckets: defaultdict[str, deque[float]] = defaultdict(deque)
_lock = Lock()


def _enforce_rate_limit(identifier: str) -> None:
    now = time.time()
    window_start = now - settings.submission_rate_limit_window_seconds

    with _lock:
        bucket = _buckets[identifier]
        while bucket and bucket[0] < window_start:
            bucket.popleft()

        if len(bucket) >= settings.submission_rate_limit_max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many submission requests. Please try again later.",
            )
        bucket.append(now)


def submission_rate_limiter(identifier_provider: Callable[[], str]) -> None:
    _enforce_rate_limit(identifier_provider())
