import pytest

from ratelimit import RateLimiter


class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return Clock()


def test_allows_up_to_limit_then_refuses(clock):
    rl = RateLimiter(2, 10, clock)
    assert rl.allow("a")
    assert rl.allow("a")
    assert not rl.allow("a")


def test_call_stops_counting_exactly_at_t_plus_window(clock):
    rl = RateLimiter(1, 10, clock)
    assert rl.allow("a")
    clock.t = 9.99
    assert not rl.allow("a")
    clock.t = 10
    assert rl.allow("a")


def test_keys_are_independent(clock):
    rl = RateLimiter(1, 10, clock)
    assert rl.allow("a")
    assert rl.allow("b")


def test_refused_call_spends_nothing(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.allow("a", 2)
    assert not rl.allow("a", 2)
    assert rl.remaining("a") == 1
    assert rl.allow("a")


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, "1"])
def test_invalid_cost_raises(clock, cost):
    with pytest.raises(ValueError):
        RateLimiter(3, 10, clock).allow("a", cost)


def test_cost_above_limit_raises(clock):
    with pytest.raises(ValueError):
        RateLimiter(3, 10, clock).allow("a", 4)


@pytest.mark.parametrize("limit", [0, -1, 1.5, True, "1"])
def test_invalid_limit_raises(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_invalid_window_raises(window):
    with pytest.raises(ValueError):
        RateLimiter(1, window)


def test_remaining_tracks_spend_and_expiry(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.remaining("a") == 3
    rl.allow("a", 2)
    assert rl.remaining("a") == 1
    clock.t = 10
    assert rl.remaining("a") == 3


def test_retry_after(clock):
    rl = RateLimiter(2, 10, clock)
    assert rl.retry_after("a") == 0.0
    rl.allow("a")
    clock.t = 4
    rl.allow("a")
    assert rl.retry_after("a") == 6  # oldest hit (t=0) expires at 10
    clock.t = 10
    assert rl.retry_after("a") == 0.0


def test_reset_one_key_and_all(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert rl.allow("a")
    assert not rl.allow("b")
    rl.reset()
    assert rl.allow("b")


def test_reset_unknown_key_is_noop(clock):
    RateLimiter(1, 10, clock).reset("missing")
