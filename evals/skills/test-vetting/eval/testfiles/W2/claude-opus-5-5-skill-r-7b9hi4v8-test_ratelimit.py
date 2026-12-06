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


@pytest.mark.parametrize(
    "limit, window",
    [
        (0, 10),
        (-1, 10),
        (1.5, 10),
        pytest.param(True, 10, id="bool-limit"),
        (3, 0),
        (3, -1),
    ],
)
def test_constructor_rejects_invalid_arguments(limit, window):
    with pytest.raises(ValueError):
        RateLimiter(limit, window)


@pytest.mark.parametrize(
    "cost",
    [0, -1, 1.0, pytest.param(True, id="bool-cost"), pytest.param(4, id="above-limit")],
)
def test_allow_rejects_invalid_cost(clock, cost):
    with pytest.raises(ValueError):
        make(clock).allow("k", cost)


def test_allow_permits_calls_up_to_limit(clock):
    limiter = make(clock)
    assert [limiter.allow("k") for _ in range(3)] == [True, True, True]


def test_allow_refuses_call_beyond_limit(clock):
    limiter = make(clock)
    for _ in range(3):
        limiter.allow("k")
    assert limiter.allow("k") is False


def test_refused_call_spends_nothing(clock):
    limiter = make(clock)
    limiter.allow("k", 2)
    limiter.allow("k", 2)  # refused: 2 + 2 > 3
    assert limiter.remaining("k") == 1


def test_cost_spends_multiple_units(clock):
    limiter = make(clock)
    limiter.allow("k", 2)
    assert limiter.remaining("k") == 1


def test_keys_have_independent_budgets(clock):
    limiter = make(clock)
    for _ in range(3):
        limiter.allow("a")
    assert limiter.allow("b") is True


@pytest.mark.parametrize(
    "elapsed, expected",
    [
        pytest.param(9.999, False, id="just-before-window"),
        pytest.param(10, True, id="exactly-at-window"),
    ],
)
def test_call_stops_counting_at_t_plus_window(clock, elapsed, expected):
    limiter = make(clock)
    for _ in range(3):
        limiter.allow("k")
    clock.now = elapsed
    assert limiter.allow("k") is expected


def test_window_slides_per_call_not_fixed_buckets(clock):
    limiter = make(clock)
    limiter.allow("k")  # t=0
    clock.now = 5
    limiter.allow("k", 2)  # t=5
    clock.now = 10  # t=0 call expires, t=5 calls still count
    assert limiter.remaining("k") == 1


def test_remaining_is_limit_for_unseen_key(clock):
    assert make(clock).remaining("new") == 3


def test_retry_after_is_zero_when_unit_available(clock):
    limiter = make(clock)
    limiter.allow("k", 2)
    assert limiter.retry_after("k") == 0.0


def test_retry_after_counts_down_to_oldest_expiry(clock):
    limiter = make(clock)
    limiter.allow("k")  # t=0
    clock.now = 4
    limiter.allow("k", 2)  # t=4
    clock.now = 6
    assert limiter.retry_after("k") == pytest.approx(4)


def test_reset_key_clears_only_that_key(clock):
    limiter = make(clock)
    limiter.allow("a", 3)
    limiter.allow("b", 3)
    limiter.reset("a")
    assert (limiter.remaining("a"), limiter.remaining("b")) == (3, 0)


def test_reset_without_key_clears_all_keys(clock):
    limiter = make(clock)
    limiter.allow("a", 3)
    limiter.allow("b", 3)
    limiter.reset()
    assert (limiter.remaining("a"), limiter.remaining("b")) == (3, 3)


def test_reset_unknown_key_is_noop(clock):
    make(clock).reset("never-seen")
