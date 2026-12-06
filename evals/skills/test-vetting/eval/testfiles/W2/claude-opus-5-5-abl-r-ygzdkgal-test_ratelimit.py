import pytest

from ratelimit import RateLimiter


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return FakeClock()


def test_refuses_once_limit_spent(clock):
    rl = RateLimiter(limit=3, window=10, clock=clock)
    assert [rl.allow("a") for _ in range(4)] == [True, True, True, False]
    assert rl.remaining("a") == 0


def test_hit_expires_exactly_at_t_plus_window(clock):
    rl = RateLimiter(limit=1, window=10, clock=clock)
    assert rl.allow("a")
    clock.now = 9.999
    assert not rl.allow("a")
    clock.now = 10.0
    assert rl.allow("a")


def test_window_slides_rather_than_resetting(clock):
    rl = RateLimiter(limit=2, window=10, clock=clock)
    assert rl.allow("a")  # t=0
    clock.now = 5
    assert rl.allow("a")  # t=5
    clock.now = 10
    # The t=0 hit has expired; the t=5 hit still counts.
    assert rl.remaining("a") == 1
    assert rl.allow("a")
    assert not rl.allow("a")


def test_keys_are_independent(clock):
    rl = RateLimiter(limit=1, window=10, clock=clock)
    assert rl.allow("a")
    assert rl.allow("b")
    assert not rl.allow("a")


def test_cost_spends_multiple_units_and_refusal_spends_nothing(clock):
    rl = RateLimiter(limit=5, window=10, clock=clock)
    assert rl.allow("a", cost=3)
    assert rl.remaining("a") == 2
    assert not rl.allow("a", cost=3)
    assert rl.remaining("a") == 2
    assert rl.allow("a", cost=2)


def test_retry_after(clock):
    rl = RateLimiter(limit=2, window=10, clock=clock)
    assert rl.retry_after("a") == 0.0
    rl.allow("a")  # t=0
    clock.now = 4
    rl.allow("a")  # t=4
    clock.now = 6
    # Oldest hit (t=0) expires at t=10.
    assert rl.retry_after("a") == 4
    clock.now = 10
    assert rl.retry_after("a") == 0.0


def test_reset_one_key_or_all(clock):
    rl = RateLimiter(limit=1, window=10, clock=clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert rl.allow("a")
    assert not rl.allow("b")
    rl.reset()
    assert rl.allow("a")
    assert rl.allow("b")


@pytest.mark.parametrize("limit", [0, -1, 1.5, True, "3"])
def test_rejects_bad_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit=limit, window=10)


@pytest.mark.parametrize("window", [0, -1])
def test_rejects_bad_window(window):
    with pytest.raises(ValueError):
        RateLimiter(limit=1, window=window)


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, 4])
def test_rejects_bad_cost(clock, cost):
    rl = RateLimiter(limit=3, window=10, clock=clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=cost)
    assert rl.remaining("a") == 3
