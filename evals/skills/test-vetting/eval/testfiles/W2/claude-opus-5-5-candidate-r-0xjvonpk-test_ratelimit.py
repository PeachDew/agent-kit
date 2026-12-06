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
    "limit, window",
    [
        pytest.param(0, 10, id="limit-zero"),
        pytest.param(2.0, 10, id="limit-float"),
        pytest.param(True, 10, id="limit-bool"),
        pytest.param(3, 0, id="window-zero"),
        pytest.param(3, -1, id="window-negative"),
    ],
)
def test_init_rejects_invalid_arguments(limit, window):
    with pytest.raises(ValueError):
        RateLimiter(limit, window)


def test_allow_refuses_call_past_limit(clock):
    rl = RateLimiter(3, 10, clock=clock)
    results = [rl.allow("k") for _ in range(4)]
    assert results == [True, True, True, False]


def test_refused_call_spends_nothing(clock):
    rl = RateLimiter(3, 10, clock=clock)
    rl.allow("k", cost=2)
    assert rl.allow("k", cost=2) is False
    assert rl.remaining("k") == 1


def test_allow_accepts_cost_that_exactly_fills_limit(clock):
    rl = RateLimiter(3, 10, clock=clock)
    rl.allow("k")
    assert rl.allow("k", cost=2) is True
    assert rl.remaining("k") == 0


@pytest.mark.parametrize(
    "cost",
    [
        pytest.param(0, id="zero"),
        pytest.param(-1, id="negative"),
        pytest.param(1.0, id="float"),
        pytest.param(True, id="bool"),
        pytest.param(4, id="above-limit"),
    ],
)
def test_allow_rejects_invalid_cost_without_spending(clock, cost):
    rl = RateLimiter(3, 10, clock=clock)
    with pytest.raises(ValueError):
        rl.allow("k", cost=cost)
    assert rl.remaining("k") == 3


@pytest.mark.parametrize(
    "elapsed, expected_remaining",
    [
        pytest.param(9.999, 0, id="just-before-window"),
        pytest.param(10.0, 1, id="exactly-at-window"),
    ],
)
def test_call_stops_counting_at_t_plus_window(clock, elapsed, expected_remaining):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("k")
    clock.t = elapsed
    assert rl.remaining("k") == expected_remaining


def test_keys_have_independent_budgets(clock):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    assert rl.allow("b") is True


def test_retry_after_is_zero_when_unit_available(clock):
    rl = RateLimiter(2, 10, clock=clock)
    rl.allow("k")
    assert rl.retry_after("k") == 0.0


def test_retry_after_counts_down_to_oldest_hit_expiry(clock):
    rl = RateLimiter(2, 10, clock=clock)
    rl.allow("k")
    clock.t = 3.0
    rl.allow("k")
    clock.t = 4.0
    assert rl.retry_after("k") == pytest.approx(6.0)


def test_reset_key_clears_only_that_key(clock):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 0)


def test_reset_without_key_clears_all_keys(clock):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 1)
