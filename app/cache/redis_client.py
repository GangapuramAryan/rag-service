"""Redis-backed caching and rate limiting.

Everything here fails *open*: if Redis is unreachable, cache reads count as
misses, cache writes are skipped, and rate-limit checks allow the request. The
service keeps working — it just loses caching/limiting until Redis is back.
"""

import hashlib
import json
import logging
from typing import Any

import redis

from app.core.config import settings

logger = logging.getLogger(__name__)

# Connection is lazy: creating the client doesn't hit Redis, individual
# commands do (and raise if it's unreachable, which we catch).
_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)


def _answer_key(user_id: str, question: str) -> str:
    # Cache key is namespaced by user, so tenants never share cached answers.
    normalized = question.strip().lower()
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return f"cache:answer:{user_id}:{digest}"


def get_cached_answer(user_id: str, question: str) -> dict[str, Any] | None:
    try:
        raw = _client.get(_answer_key(user_id, question))
        return json.loads(raw) if raw else None
    except redis.RedisError as exc:
        logger.warning("Redis read failed (%s); treating as cache miss", exc)
        return None


def set_cached_answer(user_id: str, question: str, value: dict[str, Any]) -> None:
    try:
        _client.setex(
            _answer_key(user_id, question),
            settings.cache_ttl_seconds,
            json.dumps(value),
        )
    except redis.RedisError as exc:
        logger.warning("Redis write failed (%s); skipping cache", exc)


def invalidate_user_answers(user_id: str) -> None:
    """Drop all cached answers for a user — called when their documents change,
    since new content could change what the correct answer is."""
    try:
        for key in _client.scan_iter(match=f"cache:answer:{user_id}:*"):
            _client.delete(key)
    except redis.RedisError as exc:
        logger.warning("Redis invalidation failed (%s); skipping", exc)


def check_rate_limit(user_id: str) -> tuple[bool, int]:
    """Fixed-window per-user rate limit. Returns (allowed, remaining)."""
    key = f"ratelimit:{user_id}"
    try:
        count = _client.incr(key)
        if count == 1:
            # First request in this window — start the countdown.
            _client.expire(key, settings.rate_limit_window_seconds)
        remaining = max(settings.rate_limit_max_requests - count, 0)
        return count <= settings.rate_limit_max_requests, remaining
    except redis.RedisError as exc:
        logger.warning("Redis rate-limit check failed (%s); allowing request", exc)
        return True, settings.rate_limit_max_requests
