from app.utils.cache import TTLCache


def test_returns_value_before_expiry():
    now = [0]
    cache = TTLCache(10, clock=lambda: now[0])
    cache.set("a", 1)
    now[0] = 9
    assert cache.get("a") == 1


def test_expires_after_ttl():
    now = [0]
    cache = TTLCache(10, clock=lambda: now[0])
    cache.set("a", 1)
    now[0] = 10
    assert cache.get("a") is None


def test_missing_key():
    assert TTLCache(10).get("x") is None
