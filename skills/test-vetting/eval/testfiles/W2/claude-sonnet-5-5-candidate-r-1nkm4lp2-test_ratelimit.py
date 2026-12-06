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


@pytest.fixture
def rl(clock):
    return RateLimiter(3, 10, clock=clock)


@pytest.mark.parametrize("limit", [0, -1, 1.0, "3", True, None])
def test_init_rejects_invalid_limit(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -5])
def test_init_rejects_non_positive_window(window):
    with pytest.raises(ValueError):
        RateLimiter(3, window)


def test_allow_refuses_after_limit_reached(rl):
    assert [rl.allow("k") for _ in range(4)] == [True, True, True, False]


def test_allow_tracks_keys_independently(rl):
    for _ in range(3):
        rl.allow("a")
    assert rl.allow("a") is False
    assert rl.allow("b") is True


def test_allow_with_cost_spends_that_many_units(rl):
    assert rl.allow("k", cost=2) is True
    assert rl.remaining("k") == 1


def test_allow_refused_call_spends_nothing(rl):
    rl.allow("k", cost=2)
    assert rl.allow("k", cost=2) is False
    assert rl.remaining("k") == 1
    assert rl.allow("k") is True


def test_allow_cost_equal_to_limit_is_allowed_once(rl):
    assert rl.allow("k", cost=3) is True
    assert rl.allow("k") is False


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, 4])
def test_allow_rejects_invalid_cost_and_spends_nothing(rl, cost):
    with pytest.raises(ValueError):
        rl.allow("k", cost=cost)
    assert rl.remaining("k") == 3


def test_call_stops_counting_exactly_at_t_plus_window(rl, clock):
    for _ in range(3):
        rl.allow("k")
    clock.now += 9.99
    assert rl.allow("k") is False
    clock.now += 0.01  # exactly t + window
    assert rl.allow("k") is True


def test_window_slides_rather_than_resetting(rl, clock):
    rl.allow("k")  # t=100
    clock.now = 105
    rl.allow("k", cost=2)  # t=105
    clock.now = 110  # first call expired, the other two remain
    assert rl.remaining("k") == 1


def test_remaining_for_unseen_key_is_limit(rl):
    assert rl.remaining("new") == 3


def test_retry_after_is_zero_when_under_limit(rl):
    rl.allow("k", cost=2)
    assert rl.retry_after("k") == 0.0


def test_retry_after_waits_for_oldest_hit_to_expire(rl, clock):
    rl.allow("k")  # t=100
    clock.now = 104
    rl.allow("k", cost=2)  # t=104
    clock.now = 106
    assert rl.retry_after("k") == 4.0  # 100 + 10 - 106


def test_reset_key_clears_only_that_key(rl):
    rl.allow("a", cost=3)
    rl.allow("b", cost=3)
    rl.reset("a")
    assert rl.remaining("a") == 3
    assert rl.remaining("b") == 0


def test_reset_without_key_clears_all_keys(rl):
    rl.allow("a", cost=3)
    rl.allow("b", cost=3)
    rl.reset()
    assert rl.remaining("a") == 3
    assert rl.remaining("b") == 3


def test_reset_unknown_key_is_noop(rl):
    rl.reset("never-seen")
