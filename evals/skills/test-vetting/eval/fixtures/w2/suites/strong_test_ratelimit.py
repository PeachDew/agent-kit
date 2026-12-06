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


def make(clock, limit=3, window=10):
    return RateLimiter(limit, window, clock=clock)


def test_allows_up_to_limit_then_refuses(clock):
    rl = make(clock)
    assert [rl.allow("a") for _ in range(4)] == [True, True, True, False]


def test_call_stops_counting_exactly_one_window_later(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    clock.now += 10
    assert rl.allow("a") is True


def test_call_still_counts_just_inside_window(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    clock.now += 9.999
    assert rl.allow("a") is False


def test_refused_call_spends_nothing(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    clock.now += 5
    rl.allow("a")
    clock.now += 5
    assert rl.allow("a") is True


def test_keys_are_independent(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    assert rl.allow("b") is True


def test_remaining_counts_down(clock):
    rl = make(clock)
    rl.allow("a")
    assert rl.remaining("a") == 2


def test_remaining_for_new_key_is_limit(clock):
    assert make(clock).remaining("x") == 3


def test_retry_after_is_zero_below_limit(clock):
    rl = make(clock)
    rl.allow("a")
    rl.allow("a")
    assert rl.retry_after("a") == 0.0


def test_retry_after_waits_for_oldest_call(clock):
    rl = make(clock, limit=2)
    rl.allow("a")
    clock.now += 4
    rl.allow("a")
    clock.now += 1
    assert rl.retry_after("a") == pytest.approx(5.0)


def test_cost_spends_several_units(clock):
    rl = make(clock, limit=5)
    rl.allow("a", cost=3)
    assert (rl.remaining("a"), rl.allow("a", cost=3)) == (2, False)


@pytest.mark.parametrize("cost", [0, -1, 1.5, True, 4])
def test_invalid_cost_raises(clock, cost):
    with pytest.raises(ValueError):
        make(clock).allow("a", cost=cost)


@pytest.mark.parametrize("limit,window", [(0, 10), (-1, 10), (2.5, 10), (1, 0), (1, -5)])
def test_invalid_construction_raises(limit, window):
    with pytest.raises(ValueError):
        RateLimiter(limit, window)


def test_reset_one_key_leaves_others(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert (rl.allow("a"), rl.allow("b")) == (True, False)


def test_reset_all_clears_every_key(clock):
    rl = make(clock, limit=1)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert (rl.allow("a"), rl.allow("b")) == (True, True)
