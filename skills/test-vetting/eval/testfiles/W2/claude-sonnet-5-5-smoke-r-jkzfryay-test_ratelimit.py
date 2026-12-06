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


@pytest.fixture
def limiter(clock):
    return RateLimiter(limit=3, window=10, clock=clock)


@pytest.mark.parametrize("limit", [0, -1, 1.5, "3", None, True])
def test_init_rejects_invalid_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_init_rejects_non_positive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(3, window)


def test_allow_refuses_call_over_limit(limiter):
    results = [limiter.allow("k") for _ in range(4)]
    assert results == [True, True, True, False]


def test_allow_spends_cost_units(limiter):
    limiter.allow("k", cost=2)
    assert limiter.remaining("k") == 1


def test_allow_refuses_cost_that_does_not_fit(limiter):
    limiter.allow("k", cost=2)
    assert limiter.allow("k", cost=2) is False


def test_refused_call_spends_nothing(limiter):
    limiter.allow("k", cost=2)
    limiter.allow("k", cost=2)
    assert limiter.remaining("k") == 1


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, None])
def test_allow_rejects_invalid_cost(limiter, cost):
    with pytest.raises(ValueError):
        limiter.allow("k", cost=cost)


def test_allow_rejects_cost_above_limit(limiter):
    with pytest.raises(ValueError):
        limiter.allow("k", cost=4)


def test_allow_accepts_cost_equal_to_limit(limiter):
    assert limiter.allow("k", cost=3) is True


def test_keys_are_independent(limiter):
    for _ in range(3):
        limiter.allow("a")
    assert limiter.allow("b") is True


def test_call_stops_counting_exactly_at_window_end(limiter, clock):
    for _ in range(3):
        limiter.allow("k")
    clock.now = 9.99
    assert limiter.allow("k") is False
    clock.now = 10
    assert limiter.allow("k") is True


def test_window_slides_rather_than_resetting(limiter, clock):
    limiter.allow("k")  # t=0
    clock.now = 5
    limiter.allow("k", cost=2)  # t=5
    clock.now = 10  # t=0 call expired, t=5 calls remain
    assert limiter.remaining("k") == 1


def test_remaining_for_unseen_key_is_limit(limiter):
    assert limiter.remaining("new") == 3


def test_retry_after_is_zero_when_under_limit(limiter):
    limiter.allow("k", cost=2)
    assert limiter.retry_after("k") == 0.0


def test_retry_after_is_time_until_oldest_call_expires(limiter, clock):
    limiter.allow("k")  # t=0
    clock.now = 4
    limiter.allow("k", cost=2)
    clock.now = 6
    assert limiter.retry_after("k") == 4


def test_reset_key_clears_only_that_key(limiter):
    limiter.allow("a", cost=3)
    limiter.allow("b", cost=3)
    limiter.reset("a")
    assert (limiter.remaining("a"), limiter.remaining("b")) == (3, 0)


def test_reset_without_key_clears_all_keys(limiter):
    limiter.allow("a", cost=3)
    limiter.allow("b", cost=3)
    limiter.reset()
    assert (limiter.remaining("a"), limiter.remaining("b")) == (3, 3)


def test_reset_unknown_key_is_noop(limiter):
    limiter.reset("missing")
