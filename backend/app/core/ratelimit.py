"""Per-IP, in-memory rate limiting as a FastAPI dependency.

Fixed-window counters keyed by (bucket, client IP). In-process only: at
multi-instance scale this would move to a Redis token bucket, but for a single
service it protects the login and scan paths with zero extra infrastructure.
"""
import time
from collections.abc import Callable

from fastapi import HTTPException, Request, status

from app.core.config import settings

_WINDOWS: dict[tuple[str, str], tuple[float, int]] = {}


def reset() -> None:
    _WINDOWS.clear()


def _hit(bucket: str, ip: str, limit: int, window: float) -> bool:
    now = time.monotonic()
    start, count = _WINDOWS.get((bucket, ip), (now, 0))
    if now - start >= window:
        start, count = now, 0
    count += 1
    _WINDOWS[(bucket, ip)] = (start, count)
    return count > limit


def rate_limit(bucket: str, limit: int, window: float = 60.0) -> Callable[[Request], None]:
    def dependency(request: Request) -> None:
        if not settings.rate_limit_enabled:
            return
        ip = request.client.host if request.client else "unknown"
        if _hit(bucket, ip, limit, window):
            raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Too many requests")

    return dependency
