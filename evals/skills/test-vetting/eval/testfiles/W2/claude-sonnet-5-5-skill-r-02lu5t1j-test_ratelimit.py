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
    return RateLimiter(3, 10, clock=clock)


@pytest.mark.parametrize("limit", [0, -1, 1.5, "3", None, True])
def test_init_rejects_invalid_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_init_rejects_non_positive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(1, window)


def test_allow_refuses_once_limit_spent(limiter):
    assert [limiter.allow("a") for _ in range(4)] == [True, True, True, False]


def test_refused_call_spends_nothing(limiter):
    limiter.allow("a", cost=2)
    assert limiter.allow("a", cost=2) is False
    assert limiter.remaining("a") == 1


def test_keys_are_independent(limiter):
    for _ in range(3):
        limiter.allow("a")
    assert limiter.allow("b") is True


def test_hit_stops_counting_exactly_at_window_end(limiter, clock):
    for _ in range(3):
        limiter.allow("a")
    clock.now = 9.999
    assert limiter.allow("a") is False
    clock.now = 10
    assert limiter.allow("a") is True


def test_window_slides_rather_than_resetting(limiter, clock):
    limiter.allow("a")  # t=0
    clock.now = 6
    limiter.allow("a", cost=2)  # t=6
    clock.now = 10  # t=0 hit expired, t=6 hits still count
    assert limiter.remaining("a") == 1


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, None])
def test_allow_rejects_invalid_cost(limiter, cost):
    with pytest.raises(ValueError):
        limiter.allow("a", cost=cost)


def test_allow_rejects_cost_above_limit(limiter):
    with pytest.raises(ValueError):
        limiter.allow("a", cost=4)


def test_allow_accepts_cost_equal_to_limit(limiter):
    assert limiter.allow("a", cost=3) is True
    assert limiter.remaining("a") == 0


def test_remaining_for_unseen_key_is_limit(limiter):
    assert limiter.remaining("new") == 3


def test_retry_after_is_zero_when_under_limit(limiter):
    limiter.allow("a", cost=2)
    assert limiter.retry_after("a") == 0.0


def test_retry_after_counts_down_to_oldest_hit_expiry(limiter, clock):
    limiter.allow("a")  # t=0
    clock.now = 4
    limiter.allow("a", cost=2)  # t=4
    clock.now = 7
    assert limiter.retry_after("a") == 3


def test_reset_key_clears_only_that_key(limiter):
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
    limiter.reset("missing")
