import json
import os

import redis


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not str(raw).strip():
        return default
    try:
        return int(str(raw).strip())
    except ValueError:
        return default


def _redis_host() -> str:
    return (os.getenv("REDIS_HOST") or "localhost").strip() or "localhost"


r = redis.Redis(
    host=_redis_host(),
    port=_int_env("REDIS_PORT", 6379),
    db=_int_env("REDIS_DB", 0),
    decode_responses=True,
    socket_connect_timeout=1.0,
    socket_timeout=1.0,
)


def get_cache(key: str):
    try:
        value = r.get(key)
    except Exception:
        return None
    if not value:
        return None
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return None


def set_cache(key: str, value: dict, ttl: int = 300):
    try:
        r.setex(key, ttl, json.dumps(value))
    except Exception:
        return
