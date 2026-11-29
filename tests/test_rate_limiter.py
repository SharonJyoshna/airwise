from app.utils.rate_limiter import RateLimiter


def test_blocks_after_limit_then_recovers():
    now = [0]
    limiter = RateLimiter(2, 60, clock=lambda: now[0])
    assert limiter.allow("ip") and limiter.allow("ip")
    assert not limiter.allow("ip")
    now[0] = 61
    assert limiter.allow("ip")


def test_clients_are_independent():
    limiter = RateLimiter(1, 60)
    assert limiter.allow("a") and limiter.allow("b")
    assert not limiter.allow("a")
