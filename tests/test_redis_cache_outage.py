def test_cache_misses_when_redis_is_down(monkeypatch):
    import services.cache.redis_client as redis_client

    class DownRedis:
        def get(self, key):
            raise ConnectionError("redis down")

        def setex(self, key, ttl, value):
            raise ConnectionError("redis down")

    monkeypatch.setattr(redis_client, "r", DownRedis())
    assert redis_client.get_cache("any") is None
    redis_client.set_cache("any", {"ok": True})
