from ratelimit import RateLimiter


def test_allow():
    rl = RateLimiter(5, 60)
    assert rl.allow("a")


def test_remaining():
    rl = RateLimiter(5, 60)
    rl.allow("a")
    assert rl.remaining("a")


def test_retry_after():
    rl = RateLimiter(5, 60)
    assert rl.retry_after("a") is not None


def test_reset():
    rl = RateLimiter(5, 60)
    rl.allow("a")
    rl.reset("a")
    assert rl.allow("a")
