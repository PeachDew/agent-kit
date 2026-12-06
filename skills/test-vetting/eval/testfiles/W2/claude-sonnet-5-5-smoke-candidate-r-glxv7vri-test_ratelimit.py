import pytest

from ratelimit import RateLimiter


class FakeClock:
    def __init__(self, now=100.0):
        self.now = now

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return FakeClock()


@pytest.mark.parametrize("limit", [0, -1, 1.5, True, "3"])
def test_init_rejects_invalid_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_init_rejects_non_positive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(1, window)


def test_allow_refuses_after_limit_reached(clock):
    rl = RateLimiter(2, 10, clock)
    assert [rl.allow("a") for _ in range(3)] == [True, True, False]


def test_allow_refused_call_spends_nothing(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.allow("a", cost=2)
    assert not rl.allow("a", cost=2)
    assert rl.remaining("a") == 1
    assert rl.allow("a", cost=1)


def test_allow_cost_equal_to_limit_is_allowed(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.allow("a", cost=3) is True
    assert rl.remaining("a") == 0


@pytest.mark.parametrize("cost", [0, -1, 1.0, True])
def test_allow_rejects_invalid_cost(clock, cost):
    rl = RateLimiter(3, 10, clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=cost)
    assert rl.remaining("a") == 3


def test_allow_rejects_cost_above_limit_without_spending(clock):
    rl = RateLimiter(3, 10, clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=4)
    assert rl.remaining("a") == 3


def test_hit_still_counts_just_before_window_ends(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    clock.now += 9.99
    assert rl.allow("a") is False


def test_hit_stops_counting_exactly_at_window_end(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    clock.now += 10
    assert rl.allow("a") is True


def test_window_slides_per_hit_not_per_batch(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")  # t=100
    clock.now = 105
    rl.allow("a")  # t=105
    clock.now = 110  # first hit expired, second still counts
    assert rl.remaining("a") == 1


def test_keys_are_independent(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    assert rl.allow("b") is True
    assert rl.allow("a") is False


def test_remaining_unknown_key_is_full_limit(clock):
    assert RateLimiter(5, 10, clock).remaining("new") == 5


def test_retry_after_is_zero_when_under_limit(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")
    assert rl.retry_after("a") == 0.0


def test_retry_after_counts_down_to_oldest_hit_expiry(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")  # t=100, expires 110
    clock.now = 104
    rl.allow("a")  # t=104
    clock.now = 106
    assert rl.retry_after("a") == pytest.approx(4.0)


def test_retry_after_is_zero_once_window_passes(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    clock.now += 10
    assert rl.retry_after("a") == 0.0


def test_reset_key_clears_only_that_key(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert rl.remaining("a") == 1
    assert rl.remaining("b") == 0


def test_reset_all_clears_every_key(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert rl.remaining("a") == 1
    assert rl.remaining("b") == 1


def test_reset_unknown_key_is_a_noop(clock):
    rl = RateLimiter(1, 10, clock)
    rl.reset("missing")
    assert rl.remaining("missing") == 1
