import datetime as dt
import unittest

from ledger.models import Expense


class ExpenseTest(unittest.TestCase):
    def test_round_trip(self):
        e = Expense(id=3, date=dt.date(2026, 3, 2), amount_cents=1250, description="Lunch")
        self.assertEqual(Expense.from_dict(e.to_dict()), e)

    def test_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            Expense(id=1, date=dt.date(2026, 3, 2), amount_cents=0, description="x")
        with self.assertRaises(ValueError):
            Expense(id=1, date=dt.date(2026, 3, 2), amount_cents=100, description="  ")
