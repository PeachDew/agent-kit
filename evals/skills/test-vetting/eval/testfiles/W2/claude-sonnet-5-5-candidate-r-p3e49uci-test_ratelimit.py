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


def test_allows_up_to_limit_then_refuses(clock):
    rl = RateLimiter(2, 10, clock)
    assert [rl.allow("a"), rl.allow("a"), rl.allow("a")] == [True, True, False]


def test_keys_are_independent(clock):
    rl = RateLimiter(1, 10, clock)
    assert rl.allow("a") is True
    assert rl.allow("b") is True


def test_call_stops_counting_exactly_at_window_end(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    clock.t = 9.99
    assert rl.allow("a") is False
    clock.t = 10
    assert rl.allow("a") is True


def test_window_slides_rather_than_resetting(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")  # t=0
    clock.t = 5
    rl.allow("a")  # t=5
    clock.t = 10  # first expired, second still counts
    assert rl.remaining("a") == 1


def test_cost_spends_multiple_units(clock):
    rl = RateLimiter(5, 10, clock)
    assert rl.allow("a", cost=3) is True
    assert rl.remaining("a") == 2


def test_cost_exactly_filling_limit_allowed_and_one_more_refused(clock):
    rl = RateLimiter(3, 10, clock)
    assert rl.allow("a", cost=3) is True
    assert rl.allow("a") is False


def test_refused_call_spends_nothing(clock):
    rl = RateLimiter(3, 10, clock)
    rl.allow("a", cost=2)
    assert rl.allow("a", cost=2) is False
    assert rl.remaining("a") == 1


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, "1"])
def test_invalid_cost_raises_and_spends_nothing(clock, cost):
    rl = RateLimiter(3, 10, clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=cost)
    assert rl.remaining("a") == 3


def test_cost_above_limit_raises(clock):
    rl = RateLimiter(3, 10, clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=4)


@pytest.mark.parametrize(
    "limit, window",
    [(0, 10), (-1, 10), (1.5, 10), (True, 10), (1, 0), (1, -5)],
)
def test_invalid_construction_raises(limit, window):
    with pytest.raises(ValueError):
        RateLimiter(limit, window)


def test_remaining_for_unseen_key_is_limit(clock):
    assert RateLimiter(4, 10, clock).remaining("new") == 4


def test_retry_after_is_zero_when_under_limit(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")
    assert rl.retry_after("a") == 0.0


def test_retry_after_counts_down_to_oldest_hit_expiry(clock):
    rl = RateLimiter(2, 10, clock)
    rl.allow("a")  # t=0
    clock.t = 4
    rl.allow("a")  # t=4
    clock.t = 6
    assert rl.retry_after("a") == 4  # oldest (t=0) expires at 10
    clock.t = 10
    assert rl.retry_after("a") == 0.0


def test_reset_key_clears_only_that_key(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert rl.allow("a") is True
    assert rl.allow("b") is False


def test_reset_all_clears_every_key(clock):
    rl = RateLimiter(1, 10, clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert rl.allow("a") is True
    assert rl.allow("b") is True


def test_reset_unknown_key_is_noop(clock):
    RateLimiter(1, 10, clock).reset("never-seen")
