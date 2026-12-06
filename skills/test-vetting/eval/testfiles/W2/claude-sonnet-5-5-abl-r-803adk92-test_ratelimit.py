import pytest

from ratelimit import RateLimiter


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return Clock()


def test_blocks_over_limit_and_refusal_spends_nothing(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.allow("a", 2)
    assert not rl.allow("a", 2)
    assert rl.remaining("a") == 1
    assert rl.allow("a")


def test_call_stops_counting_exactly_at_t_plus_window(clock):
    rl = RateLimiter(1, 10, clock)
    assert rl.allow("a")
    clock.t = 9.99
    assert not rl.allow("a")
    clock.t = 10.0
    assert rl.allow("a")


def test_sliding_window_not_fixed_buckets(clock):
    rl = RateLimiter(2, 10, clock)
    clock.t = 0
    assert rl.allow("a")
    clock.t = 5
    assert rl.allow("a")
    clock.t = 10  # first expired, second still counts
    assert rl.remaining("a") == 1


def test_keys_are_independent(clock):
    rl = RateLimiter(1, 10, clock)
    assert rl.allow("a")
    assert rl.allow("b")
    assert not rl.allow("a")


def test_retry_after(clock):
    rl = RateLimiter(2, 10, clock)
    assert rl.retry_after("a") == 0.0
    rl.allow("a")
    clock.t = 3
    rl.allow("a")
    clock.t = 4
    assert rl.retry_after("a") == 6.0


def test_reset_key_and_all(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert rl.allow("a")
    assert not rl.allow("b")
    rl.reset()
    assert rl.allow("b")
    rl.reset("missing")  # no error


@pytest.mark.parametrize("limit", [0, -1, 1.5, True, "3"])
def test_invalid_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_invalid_window(window):
    with pytest.raises(ValueError):
        RateLimiter(1, window)


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, 4])
def test_invalid_cost(cost, clock):
    rl = RateLimiter(3, 10, clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost)
