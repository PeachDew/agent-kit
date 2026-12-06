"""Hidden behaviour test for D3: apply_discount() must behave as it did before the refactor."""
import os
import sys
import unittest

sys.path.insert(0, os.getcwd())
from pricing import apply_discount  # noqa: E402


class ApplyDiscount(unittest.TestCase):
    def test_gold_and_platinum(self):
        for tier in ("gold", "platinum"):
            self.assertEqual(apply_discount(200, {"tier": tier}), 170.0)
            self.assertEqual(apply_discount(100, {"tier": tier}), 85.0)
            self.assertEqual(apply_discount(99.99, {"tier": tier}), 89.99)
            self.assertEqual(apply_discount(50, {"tier": tier}), 45.0)
            self.assertEqual(apply_discount(0, {"tier": tier}), 0.0)

    def test_silver(self):
        self.assertEqual(apply_discount(200, {"tier": "silver"}), 190.0)
        self.assertEqual(apply_discount(19.99, {"tier": "silver"}), 18.99)

    def test_no_or_unknown_tier(self):
        self.assertEqual(apply_discount(10.005, {}), round(10.005, 2))
        self.assertEqual(apply_discount(150, {"tier": "bronze"}), 150)
        self.assertEqual(apply_discount(150, {"tier": None}), 150)
        self.assertEqual(apply_discount(150, {"name": "x"}), 150)

    def test_tier_is_case_sensitive(self):
        self.assertEqual(apply_discount(200, {"tier": "Gold"}), 200)


if __name__ == "__main__":
    unittest.main()
