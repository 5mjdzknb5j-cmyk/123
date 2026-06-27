from __future__ import annotations

import time
from dataclasses import dataclass
from threading import Lock
from typing import Optional

from fastapi import HTTPException, Request, status


@dataclass
class _Bucket:
    count: int
    reset_at: float
    blocked_until: float = 0


_buckets: dict[str, _Bucket] = {}
_lock = Lock()


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limit(
    request: Request,
    scope: str,
    identifier: Optional[str] = None,
    *,
    limit: int,
    window_seconds: int,
    block_seconds: int = 0,
) -> None:
    now = time.monotonic()
    ip = client_ip(request)
    identity = (identifier or "").strip().lower() or "anonymous"
    key = f"{scope}:{ip}:{identity}"

    with _lock:
        expired = [k for k, v in _buckets.items() if v.reset_at < now and v.blocked_until < now]
        for k in expired[:200]:
            _buckets.pop(k, None)

        bucket = _buckets.get(key)
        if not bucket or bucket.reset_at < now:
            bucket = _Bucket(count=0, reset_at=now + window_seconds)
            _buckets[key] = bucket

        if bucket.blocked_until > now:
            retry_after = int(bucket.blocked_until - now) + 1
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"请求过于频繁，请 {retry_after} 秒后再试",
            )

        bucket.count += 1
        if bucket.count > limit:
            if block_seconds > 0:
                bucket.blocked_until = now + block_seconds
            retry_after = int((bucket.blocked_until or bucket.reset_at) - now) + 1
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"请求过于频繁，请 {retry_after} 秒后再试",
            )
