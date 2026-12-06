import datetime as dt
import json
import unittest

from ledger import storage
from ledger.models import Expense
from tests.helpers import LedgerDir


class StorageTest(unittest.TestCase):
    def test_missing_file_is_empty(self):
        with LedgerDir() as d:
            self.assertEqual(storage.load(d.path), [])

    def test_save_then_load(self):
        expenses = [Expense(1, dt.date(2026, 1, 5), 900, "Coffee beans"),
                    Expense(2, dt.date(2026, 2, 1), 120000, "Rent")]
        with LedgerDir() as d:
            storage.save(d.path, expenses)
            self.assertEqual(storage.load(d.path), expenses)

    def test_rejects_unknown_version(self):
        with LedgerDir() as d:
            with open(d.path, "w") as f:
                json.dump({"version": 99, "expenses": []}, f)
            with self.assertRaises(ValueError):
                storage.load(d.path)
