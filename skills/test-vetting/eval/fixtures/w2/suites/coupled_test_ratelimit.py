import pytest

from ratelimit import RateLimiter


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def test_allow_records_hit():
    clock = FakeClock()
    rl = RateLimiter(2, 10, clock=clock)
    rl.allow("a")
    assert list(rl._hits["a"]) == [0.0]


def test_prune_drops_expired():
    clock = FakeClock()
    rl = RateLimiter(2, 10, clock=clock)
    rl.allow("a")
    assert len(rl._prune("a", 10.0)) == 0


def test_limit_stored():
    rl = RateLimiter(3, 10)
    assert rl._limit == 3 and rl._window == 10


def test_refuses_over_limit():
    clock = FakeClock()
    rl = RateLimiter(1, 10, clock=clock)
    assert rl.allow("a") is True
    assert rl.allow("a") is False
    with pytest.raises(ValueError):
        rl.allow("a", cost=0)
