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
def test_init_rejects_nonpositive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(3, window)


def test_allow_refuses_once_limit_is_spent(limiter):
    assert [limiter.allow("a") for _ in range(4)] == [True, True, True, False]


def test_allow_tracks_keys_independently(limiter):
    for _ in range(3):
        limiter.allow("a")
    assert limiter.allow("b") is True


def test_allow_cost_spends_multiple_units(limiter):
    limiter.allow("a", cost=2)
    assert limiter.remaining("a") == 1


def test_allow_refused_call_spends_nothing(limiter):
    limiter.allow("a", cost=2)
    assert limiter.allow("a", cost=2) is False
    assert limiter.remaining("a") == 1


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, None])
def test_allow_rejects_invalid_cost(limiter, cost):
    with pytest.raises(ValueError):
        limiter.allow("a", cost=cost)


def test_allow_rejects_cost_above_limit(limiter):
    with pytest.raises(ValueError):
        limiter.allow("a", cost=4)


def test_call_stops_counting_exactly_at_window_end(limiter, clock):
    for _ in range(3):
        limiter.allow("a")
    clock.now = 9.99
    assert limiter.allow("a") is False
    clock.now = 10
    assert limiter.allow("a") is True


def test_window_slides_rather_than_resetting(limiter, clock):
    limiter.allow("a")  # t=0
    clock.now = 5
    limiter.allow("a", cost=2)  # t=5
    clock.now = 10  # t=0 hit expired, t=5 hits remain
    assert limiter.remaining("a") == 1


def test_remaining_is_full_for_unknown_key(limiter):
    assert limiter.remaining("nobody") == 3


def test_retry_after_is_zero_when_under_limit(limiter):
    limiter.allow("a")
    assert limiter.retry_after("a") == 0.0


def test_retry_after_is_time_until_oldest_hit_expires(limiter, clock):
    limiter.allow("a")  # t=0
    clock.now = 2
    limiter.allow("a", cost=2)  # t=2
    clock.now = 4
    assert limiter.retry_after("a") == 6


def test_reset_key_leaves_other_keys(limiter):
    limiter.allow("a")
    limiter.allow("b")
    limiter.reset("a")
    assert (limiter.remaining("a"), limiter.remaining("b")) == (3, 2)


def test_reset_without_key_clears_all(limiter):
    limiter.allow("a")
    limiter.allow("b")
    limiter.reset()
    assert (limiter.remaining("a"), limiter.remaining("b")) == (3, 3)


def test_reset_unknown_key_is_noop(limiter):
    limiter.reset("nobody")
