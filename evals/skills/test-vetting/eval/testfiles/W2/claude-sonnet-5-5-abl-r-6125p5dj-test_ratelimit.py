import unittest

from ratelimit import RateLimiter


class FakeClock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


class RateLimiterTest(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()

    def make(self, limit, window=10):
        return RateLimiter(limit, window, self.clock)

    def test_allows_up_to_limit_then_refuses(self):
        rl = self.make(2)
        self.assertTrue(rl.allow("a"))
        self.assertTrue(rl.allow("a"))
        self.assertFalse(rl.allow("a"))

    def test_call_stops_counting_exactly_at_t_plus_window(self):
        rl = self.make(1)
        self.assertTrue(rl.allow("a"))
        self.clock.t = 9.99
        self.assertFalse(rl.allow("a"))
        self.clock.t = 10
        self.assertTrue(rl.allow("a"))

    def test_keys_are_independent(self):
        rl = self.make(1)
        self.assertTrue(rl.allow("a"))
        self.assertTrue(rl.allow("b"))

    def test_refused_call_spends_nothing(self):
        rl = self.make(3)
        self.assertTrue(rl.allow("a", 2))
        self.assertFalse(rl.allow("a", 2))
        self.assertEqual(rl.remaining("a"), 1)
        self.assertTrue(rl.allow("a"))

    def test_cost_spends_multiple_units(self):
        rl = self.make(5)
        rl.allow("a", 3)
        self.assertEqual(rl.remaining("a"), 2)

    def test_sliding_window_expires_hits_individually(self):
        rl = self.make(2)
        rl.allow("a")
        self.clock.t = 5
        rl.allow("a")
        self.clock.t = 10  # first hit expired, second still counts
        self.assertEqual(rl.remaining("a"), 1)

    def test_invalid_cost_raises(self):
        rl = self.make(5)
        for cost in [0, -1, 1.5, "1", True, None]:
            with self.subTest(cost=cost):
                with self.assertRaises(ValueError):
                    rl.allow("a", cost)

    def test_cost_above_limit_raises(self):
        with self.assertRaises(ValueError):
            self.make(2).allow("a", 3)

    def test_invalid_limit_raises(self):
        for limit in [0, -1, 1.5, True, "2"]:
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    RateLimiter(limit, 10)

    def test_invalid_window_raises(self):
        for window in [0, -1]:
            with self.subTest(window=window):
                with self.assertRaises(ValueError):
                    RateLimiter(1, window)

    def test_remaining_unknown_key_is_limit(self):
        self.assertEqual(self.make(4).remaining("new"), 4)

    def test_retry_after(self):
        rl = self.make(2)
        self.assertEqual(rl.retry_after("a"), 0.0)
        rl.allow("a")
        self.assertEqual(rl.retry_after("a"), 0.0)  # not yet full
        self.clock.t = 3
        rl.allow("a")
        self.clock.t = 4
        self.assertEqual(rl.retry_after("a"), 6)  # oldest hit (t=0) expires at 10
        self.clock.t = 10
        self.assertEqual(rl.retry_after("a"), 0.0)

    def test_reset_one_key(self):
        rl = self.make(1)
        rl.allow("a")
        rl.allow("b")
        rl.reset("a")
        self.assertTrue(rl.allow("a"))
        self.assertFalse(rl.allow("b"))
        rl.reset("missing")  # no error

    def test_reset_all(self):
        rl = self.make(1)
        rl.allow("a")
        rl.allow("b")
        rl.reset()
        self.assertTrue(rl.allow("a"))
        self.assertTrue(rl.allow("b"))


if __name__ == "__main__":
    unittest.main()
