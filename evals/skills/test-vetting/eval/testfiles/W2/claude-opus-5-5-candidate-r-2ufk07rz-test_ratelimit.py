import pytest

from ratelimit import RateLimiter


class FakeClock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return FakeClock()


@pytest.mark.parametrize(
    "limit",
    [0, -1, 1.5, pytest.param(True, id="bool"), "3"],
)
def test_init_rejects_bad_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_init_rejects_nonpositive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(1, window)


def test_allow_refuses_call_past_limit(clock):
    rl = RateLimiter(3, 10, clock=clock)
    results = [rl.allow("a") for _ in range(4)]
    assert results == [True, True, True, False]


def test_allow_accepts_cost_equal_to_limit(clock):
    rl = RateLimiter(3, 10, clock=clock)
    assert rl.allow("a", cost=3) is True


def test_allow_refused_call_spends_nothing(clock):
    rl = RateLimiter(3, 10, clock=clock)
    rl.allow("a", cost=2)
    assert rl.allow("a", cost=2) is False
    assert rl.remaining("a") == 1


@pytest.mark.parametrize(
    "cost",
    [0, -1, 1.5, pytest.param(True, id="bool"), pytest.param(4, id="over-limit")],
)
def test_allow_rejects_bad_cost_without_spending(clock, cost):
    rl = RateLimiter(3, 10, clock=clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=cost)
    assert rl.remaining("a") == 3


@pytest.mark.parametrize(
    "elapsed, expected_remaining",
    [
        pytest.param(9.999, 0, id="just-inside-window"),
        pytest.param(10, 1, id="exactly-window-expires"),
    ],
)
def test_hit_expires_exactly_window_seconds_later(clock, elapsed, expected_remaining):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    clock.t = elapsed
    assert rl.remaining("a") == expected_remaining


def test_keys_have_independent_budgets(clock):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    assert rl.allow("b") is True


def test_remaining_counts_cost_units(clock):
    rl = RateLimiter(5, 10, clock=clock)
    rl.allow("a", cost=3)
    assert rl.remaining("a") == 2


def test_retry_after_is_zero_with_room_left(clock):
    rl = RateLimiter(2, 10, clock=clock)
    rl.allow("a")
    assert rl.retry_after("a") == 0.0


def test_retry_after_waits_for_oldest_hit_to_expire(clock):
    rl = RateLimiter(2, 10, clock=clock)
    rl.allow("a")
    clock.t = 3
    rl.allow("a")
    clock.t = 5
    assert rl.retry_after("a") == 5.0


def test_reset_key_clears_only_that_key(clock):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 0)


def test_reset_without_key_clears_all(clock):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 1)
