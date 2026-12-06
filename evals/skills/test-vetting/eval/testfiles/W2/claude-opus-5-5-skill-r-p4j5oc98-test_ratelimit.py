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
    "limit",
    [0, -1, 1.5, "3", pytest.param(True, id="bool")],
)
def test_init_rejects_invalid_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_init_rejects_non_positive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(3, window)


@pytest.mark.parametrize(
    "cost",
    [0, -1, 1.5, pytest.param(True, id="bool"), pytest.param(4, id="above-limit")],
)
def test_allow_rejects_invalid_cost(clock, cost):
    rl = make(clock, limit=3)
    with pytest.raises(ValueError):
        rl.allow("k", cost)


def test_allow_accepts_calls_up_to_limit(clock):
    rl = make(clock, limit=3)
    assert [rl.allow("k") for _ in range(3)] == [True, True, True]


def test_allow_refuses_call_over_limit(clock):
    rl = make(clock, limit=3)
    for _ in range(3):
        rl.allow("k")
    assert rl.allow("k") is False


def test_refused_call_spends_nothing(clock):
    rl = make(clock, limit=3)
    rl.allow("k", 2)
    rl.allow("k", 2)  # refused: 2 + 2 > 3
    assert rl.remaining("k") == 1


def test_allow_refuses_cost_that_would_overflow(clock):
    rl = make(clock, limit=3)
    rl.allow("k", 2)
    assert rl.allow("k", 2) is False


def test_keys_are_independent(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    assert rl.allow("b") is True


def test_call_still_counts_just_before_window_ends(clock):
    rl = make(clock, limit=1, window=10)
    rl.allow("k")
    clock.now = 9.999
    assert rl.allow("k") is False


def test_call_stops_counting_exactly_at_window_end(clock):
    rl = make(clock, limit=1, window=10)
    rl.allow("k")
    clock.now = 10
    assert rl.allow("k") is True


def test_window_slides_rather_than_resetting(clock):
    rl = make(clock, limit=2, window=10)
    rl.allow("k")  # t=0
    clock.now = 5
    rl.allow("k")  # t=5
    clock.now = 10  # t=0 call expired, t=5 call still counts
    assert rl.remaining("k") == 1


def test_remaining_is_limit_for_unseen_key(clock):
    rl = make(clock, limit=3)
    assert rl.remaining("k") == 3


def test_remaining_counts_cost_units(clock):
    rl = make(clock, limit=3)
    rl.allow("k", 2)
    assert rl.remaining("k") == 1


def test_retry_after_is_zero_when_unit_available(clock):
    rl = make(clock, limit=2)
    rl.allow("k")
    assert rl.retry_after("k") == 0.0


def test_retry_after_waits_for_oldest_call_to_expire(clock):
    rl = make(clock, limit=2, window=10)
    rl.allow("k")  # t=0
    clock.now = 4
    rl.allow("k")  # t=4
    clock.now = 7
    assert rl.retry_after("k") == pytest.approx(3)


def test_retry_after_matches_when_allow_succeeds(clock):
    rl = make(clock, limit=1, window=10)
    rl.allow("k")
    clock.now = 2
    clock.now += rl.retry_after("k")
    assert rl.allow("k") is True


def test_reset_key_clears_only_that_key(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 0)


def test_reset_without_key_clears_all_keys(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert (rl.remaining("a"), rl.remaining("b")) == (1, 1)


def test_reset_unknown_key_is_noop(clock):
    rl = make(clock, limit=1)
    rl.reset("missing")
    assert rl.remaining("missing") == 1
