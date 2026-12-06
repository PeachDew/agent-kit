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


@pytest.mark.parametrize(
    "limit",
    [0, -1, 1.5, pytest.param(True, id="bool-is-not-int")],
)
def test_init_rejects_invalid_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_init_rejects_non_positive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(1, window)


def test_allow_permits_up_to_limit_then_refuses(clock):
    rl = RateLimiter(3, 10, clock)
    results = [rl.allow("k") for _ in range(4)]
    assert results == [True, True, True, False]


def test_refused_call_spends_nothing(clock):
    rl = RateLimiter(3, 10, clock)
    rl.allow("k", cost=2)
    assert rl.allow("k", cost=2) is False
    assert rl.remaining("k") == 1


@pytest.mark.parametrize(
    "cost",
    [0, -1, 1.5, pytest.param(True, id="bool-is-not-int"), pytest.param(4, id="above-limit")],
)
def test_allow_rejects_invalid_cost_without_spending(clock, cost):
    rl = RateLimiter(3, 10, clock)
    with pytest.raises(ValueError):
        rl.allow("k", cost=cost)
    assert rl.remaining("k") == 3


def test_allow_cost_equal_to_limit_is_permitted(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.allow("k", cost=3) is True


def test_keys_are_independent(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    assert rl.allow("b") is True


@pytest.mark.parametrize(
    "elapsed, expected",
    [
        pytest.param(9.999, False, id="just-before-window"),
        pytest.param(10, True, id="exactly-at-window"),
    ],
)
def test_call_stops_counting_at_t_plus_window(clock, elapsed, expected):
    rl = RateLimiter(1, 10, clock)
    rl.allow("k")
    clock.now = elapsed
    assert rl.allow("k") is expected


def test_window_slides_per_call_not_fixed_buckets(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("k")  # t=0
    clock.now = 5
    rl.allow("k")  # t=5
    clock.now = 10  # first call expired, second still counts
    assert rl.remaining("k") == 1


def test_remaining_for_unseen_key_is_limit(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.remaining("new") == 3


def test_retry_after_is_zero_when_a_unit_is_available(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("k")
    assert rl.retry_after("k") == 0.0


def test_retry_after_is_time_until_oldest_call_expires(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("k")  # t=0
    clock.now = 3
    rl.allow("k")  # t=3
    clock.now = 4
    assert rl.retry_after("k") == pytest.approx(6)


def test_reset_key_clears_only_that_key(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 0)


def test_reset_without_key_clears_all_keys(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 1)


def test_reset_unknown_key_is_noop(clock):
    rl = RateLimiter(1, 10, clock)
    rl.reset("missing")
    assert rl.remaining("missing") == 1
