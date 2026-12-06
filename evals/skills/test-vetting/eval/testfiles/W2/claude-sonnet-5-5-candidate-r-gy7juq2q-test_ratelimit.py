import pytest

from ratelimit import RateLimiter


class FakeClock:
    def __init__(self, t=100.0):
        self.t = t

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return FakeClock()


@pytest.mark.parametrize("limit", [0, -1, 1.5, "3", True, None])
def test_init_rejects_invalid_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_init_rejects_non_positive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(1, window)


def test_allow_refuses_call_that_exceeds_limit(clock):
    rl = RateLimiter(2, 10, clock)
    assert rl.allow("a") is True
    assert rl.allow("a") is True
    assert rl.allow("a") is False


def test_allow_cost_exactly_filling_limit_is_allowed(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.allow("a", cost=3) is True
    assert rl.remaining("a") == 0


def test_allow_cost_one_over_remaining_is_refused_and_spends_nothing(clock):
    rl = RateLimiter(3, 10, clock)
    rl.allow("a", cost=2)
    assert rl.allow("a", cost=2) is False
    assert rl.remaining("a") == 1


@pytest.mark.parametrize("cost", [0, -1, 1.0, True, None])
def test_allow_rejects_invalid_cost_without_spending(clock, cost):
    rl = RateLimiter(3, 10, clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=cost)
    assert rl.remaining("a") == 3


def test_allow_rejects_cost_above_limit_without_spending(clock):
    rl = RateLimiter(3, 10, clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=4)
    assert rl.remaining("a") == 3


def test_keys_are_independent(clock):
    rl = RateLimiter(1, 10, clock)
    assert rl.allow("a") is True
    assert rl.allow("b") is True
    assert rl.allow("a") is False


def test_hit_still_counts_just_before_window_ends(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    clock.t += 9.99
    assert rl.allow("a") is False


def test_hit_stops_counting_exactly_at_window_end(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    clock.t += 10
    assert rl.allow("a") is True


def test_window_slides_rather_than_resetting(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")  # t=100
    clock.t = 105
    rl.allow("a")  # t=105
    clock.t = 110  # first expired, second still counts
    assert rl.remaining("a") == 1


def test_remaining_for_unseen_key_is_limit(clock):
    assert RateLimiter(5, 10, clock).remaining("new") == 5


def test_retry_after_is_zero_when_under_limit(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")
    assert rl.retry_after("a") == 0.0


def test_retry_after_is_time_until_oldest_hit_expires(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")  # t=100
    clock.t = 104
    rl.allow("a")  # t=104
    clock.t = 106
    assert rl.retry_after("a") == pytest.approx(4.0)


def test_retry_after_with_multi_unit_oldest_call_uses_first_unit(clock):
    rl = RateLimiter(3, 10, clock)
    rl.allow("a", cost=3)
    clock.t += 4
    assert rl.retry_after("a") == pytest.approx(6.0)


def test_reset_key_clears_only_that_key(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert rl.allow("a") is True
    assert rl.allow("b") is False


def test_reset_none_clears_all_keys(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert rl.remaining("a") == 1
    assert rl.remaining("b") == 1


def test_reset_unknown_key_is_noop(clock):
    RateLimiter(1, 10, clock).reset("never-seen")
