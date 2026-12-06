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


def make(clock, limit=3, window=10):
    return RateLimiter(limit, window, clock=clock)


def test_allow_refuses_once_limit_is_spent(clock):
    rl = make(clock)
    for _ in range(3):
        rl.allow("a")
    assert rl.allow("a") is False


def test_refused_call_spends_nothing(clock):
    rl = make(clock)
    rl.allow("a", cost=2)
    rl.allow("a", cost=2)  # refused: 2 + 2 > 3
    assert rl.remaining("a") == 1


def test_multi_unit_cost_that_fits_exactly_is_allowed(clock):
    rl = make(clock)
    rl.allow("a", cost=1)
    assert rl.allow("a", cost=2) is True


@pytest.mark.parametrize(
    "elapsed, allowed",
    [
        pytest.param(9.999, False, id="just-before-expiry"),
        pytest.param(10, True, id="exactly-at-expiry"),
    ],
)
def test_call_stops_counting_at_t_plus_window(clock, elapsed, allowed):
    rl = make(clock, limit=1)
    rl.allow("a")
    clock.now = elapsed
    assert rl.allow("a") is allowed


def test_window_slides_per_call_not_in_fixed_buckets(clock):
    rl = make(clock, limit=2)
    rl.allow("a")       # t=0, expires at 10
    clock.now = 5
    rl.allow("a")       # t=5, expires at 15
    clock.now = 12
    assert rl.remaining("a") == 1


def test_keys_have_independent_budgets(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    assert rl.allow("b") is True


def test_retry_after_is_zero_when_a_unit_is_available(clock):
    rl = make(clock)
    rl.allow("a", cost=2)
    assert rl.retry_after("a") == 0.0


def test_retry_after_counts_down_to_oldest_hit_expiry(clock):
    rl = make(clock, limit=2)
    clock.now = 1
    rl.allow("a")
    clock.now = 4
    rl.allow("a")
    clock.now = 6
    assert rl.retry_after("a") == pytest.approx(5)  # oldest hit (t=1) expires at 11


def test_reset_key_clears_only_that_key(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 0)


def test_reset_without_key_clears_every_key(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 1)


@pytest.mark.parametrize(
    "cost",
    [0, -1, 1.0, True, pytest.param(4, id="exceeds-limit")],
)
def test_allow_rejects_invalid_cost(clock, cost):
    rl = make(clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=cost)


@pytest.mark.parametrize(
    "limit, window",
    [
        pytest.param(0, 10, id="zero-limit"),
        pytest.param(2.5, 10, id="float-limit"),
        pytest.param(True, 10, id="bool-limit"),
        pytest.param(3, 0, id="zero-window"),
        pytest.param(3, -1, id="negative-window"),
    ],
)
def test_constructor_rejects_invalid_arguments(limit, window):
    with pytest.raises(ValueError):
        RateLimiter(limit, window)
