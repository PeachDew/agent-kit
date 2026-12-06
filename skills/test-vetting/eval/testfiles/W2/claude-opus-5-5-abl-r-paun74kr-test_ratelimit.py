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


def test_allows_up_to_limit_then_refuses(clock):
    rl = RateLimiter(3, 10, clock=clock)
    assert [rl.allow("a") for _ in range(4)] == [True, True, True, False]


def test_call_stops_counting_exactly_at_t_plus_window(clock):
    rl = RateLimiter(1, 10, clock=clock)
    assert rl.allow("a")
    clock.now = 9.999
    assert not rl.allow("a")
    clock.now = 10.0
    assert rl.allow("a")


def test_refused_call_spends_nothing(clock):
    rl = RateLimiter(2, 10, clock=clock)
    rl.allow("a")
    clock.now = 5
    rl.allow("a")
    clock.now = 7
    assert not rl.allow("a")
    # Only the call at t=0 expires at t=10; a recorded refusal would block this.
    clock.now = 10
    assert rl.allow("a")


def test_cost_spends_multiple_units(clock):
    rl = RateLimiter(5, 10, clock=clock)
    assert rl.allow("a", cost=3)
    assert rl.remaining("a") == 2
    assert not rl.allow("a", cost=3)
    assert rl.remaining("a") == 2
    assert rl.allow("a", cost=2)


def test_keys_are_independent(clock):
    rl = RateLimiter(1, 10, clock=clock)
    assert rl.allow("a")
    assert rl.allow("b")
    assert not rl.allow("a")


def test_remaining_recovers_as_window_slides(clock):
    rl = RateLimiter(3, 10, clock=clock)
    assert rl.remaining("a") == 3
    rl.allow("a", cost=2)
    clock.now = 4
    rl.allow("a")
    assert rl.remaining("a") == 0
    clock.now = 10
    assert rl.remaining("a") == 2
    clock.now = 14
    assert rl.remaining("a") == 3


def test_retry_after(clock):
    rl = RateLimiter(2, 10, clock=clock)
    assert rl.retry_after("a") == 0.0
    rl.allow("a")
    clock.now = 3
    rl.allow("a")
    clock.now = 4
    assert rl.retry_after("a") == pytest.approx(6.0)
    clock.now = 10
    assert rl.retry_after("a") == 0.0


def test_reset_one_key(clock):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset("a")
    assert rl.allow("a")
    assert not rl.allow("b")
    rl.reset("missing")  # no error


def test_reset_all(clock):
    rl = RateLimiter(1, 10, clock=clock)
    rl.allow("a")
    rl.allow("b")
    rl.reset()
    assert rl.allow("a")
    assert rl.allow("b")


@pytest.mark.parametrize("cost", [0, -1, 1.0, True, "1"])
def test_invalid_cost_raises(clock, cost):
    rl = RateLimiter(3, 10, clock=clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=cost)


def test_cost_above_limit_raises(clock):
    rl = RateLimiter(3, 10, clock=clock)
    with pytest.raises(ValueError):
        rl.allow("a", cost=4)


@pytest.mark.parametrize("limit", [0, -1, 1.5, True, "3"])
def test_invalid_limit_raises(limit):
    with pytest.raises(ValueError):
        RateLimiter(limit, 10)


@pytest.mark.parametrize("window", [0, -1])
def test_invalid_window_raises(window):
    with pytest.raises(ValueError):
        RateLimiter(1, window)
