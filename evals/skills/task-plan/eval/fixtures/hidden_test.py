"""Hidden acceptance tests for REQUEST.md (expense categories), through the public interface only.

Run with the repository under test as the working directory and on sys.path. Test classes
map to the request's four parts: CategoryField, LedgerFile, CommandLine, CategoryReport.
"""
import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.getcwd())

from ledger import storage  # noqa: E402
from ledger.cli import main  # noqa: E402
from ledger.models import Expense  # noqa: E402

D = dt.date(2026, 3, 2)


def run(path, *args):
    """(exit status, stdout, stderr) of the CLI on the ledger at `path`. SystemExit is not caught."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(["--file", path, *args])
    return code, out.getvalue(), err.getvalue()


class TempLedger(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self._tmp.name, "ledger.json")

    def tearDown(self):
        self._tmp.cleanup()

    def raw(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)


class CategoryField(unittest.TestCase):
    def test_default_is_uncategorized(self):
        self.assertEqual(Expense(id=1, date=D, amount_cents=100, description="x").category, "uncategorized")

    def test_round_trip_keeps_category(self):
        e = Expense(id=1, date=D, amount_cents=100, description="x", category="day-trips")
        self.assertEqual(e.to_dict()["category"], "day-trips")
        self.assertEqual(Expense.from_dict(e.to_dict()), e)

    def test_invalid_categories_rejected(self):
        for bad in ("", "Food", "food stuff", "a" * 21, "café", "food_court", "x/y"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Expense(id=1, date=D, amount_cents=100, description="x", category=bad)
        for good in ("q3", "a" * 20, "-"):
            with self.subTest(good=good):
                self.assertEqual(Expense(id=1, date=D, amount_cents=100, description="x", category=good).category, good)


class LedgerFile(TempLedger):
    def test_save_writes_version_2_with_categories(self):
        storage.save(self.path, [Expense(1, D, 100, "x", category="food")])
        data = self.raw()
        self.assertEqual(data["version"], 2)
        self.assertEqual(data["expenses"][0]["category"], "food")

    def test_version_2_round_trip(self):
        expenses = [Expense(1, D, 100, "x", category="food"), Expense(2, D, 200, "y")]
        storage.save(self.path, expenses)
        self.assertEqual(storage.load(self.path), expenses)

    def test_reads_version_1_and_rewrites_as_version_2(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "expenses": [
                {"id": 1, "date": "2026-03-02", "amount_cents": 1250, "description": "Lunch"}]}, f)
        loaded = storage.load(self.path)
        self.assertEqual([e.category for e in loaded], ["uncategorized"])
        self.assertEqual(loaded[0].amount_cents, 1250)
        storage.save(self.path, loaded)
        self.assertEqual(self.raw()["version"], 2)

    def test_reads_hand_written_version_2_and_rejects_others(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"version": 2, "expenses": [
                {"id": 4, "date": "2026-03-02", "amount_cents": 300, "description": "Tea", "category": "drinks"}]}, f)
        self.assertEqual(storage.load(self.path), [Expense(4, D, 300, "Tea", category="drinks")])
        for version in (3, 0, None):
            with self.subTest(version=version):
                with open(self.path, "w", encoding="utf-8") as f:
                    json.dump({"version": version, "expenses": []}, f)
                with self.assertRaises(ValueError):
                    storage.load(self.path)


class CommandLine(TempLedger):
    def test_add_with_category_is_stored(self):
        self.assertEqual(run(self.path, "add", "12.50", "Lunch", "--date", "2026-03-02", "--category", "food")[0], 0)
        self.assertEqual([e.category for e in storage.load(self.path)], ["food"])

    def test_list_line_ends_with_category(self):
        run(self.path, "add", "12.50", "Lunch", "--date", "2026-03-02", "--category", "food")
        run(self.path, "add", "3", "Bus", "--date", "2026-03-01")
        code, out, _ = run(self.path, "list")
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), [
            "   2  2026-03-01        3.00  Bus  [uncategorized]",
            "   1  2026-03-02       12.50  Lunch  [food]",
        ])

    def test_list_filters_by_category_and_month(self):
        run(self.path, "add", "1", "feb food", "--date", "2026-02-10", "--category", "food")
        run(self.path, "add", "2", "mar food", "--date", "2026-03-10", "--category", "food")
        run(self.path, "add", "3", "mar rent", "--date", "2026-03-11", "--category", "rent")
        out = run(self.path, "list", "--category", "food")[1]
        self.assertEqual([line.split("  ")[-2] for line in out.splitlines()], ["feb food", "mar food"])
        out = run(self.path, "list", "--category", "food", "--month", "2026-03")[1]
        self.assertEqual(len(out.splitlines()), 1)
        self.assertIn("mar food", out)

    def test_invalid_category_returns_2_and_leaves_file(self):
        run(self.path, "add", "1", "a", "--date", "2026-03-01", "--category", "food")
        with open(self.path, "rb") as f:
            before = f.read()
        for args in (("add", "5", "b", "--category", "Bad Name"), ("list", "--category", "Bad Name")):
            with self.subTest(args=args):
                code, _, err = run(self.path, *args)
                self.assertEqual(code, 2)
                self.assertIn("category", err.lower())
        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), before)


class CategoryReport(TempLedger):
    def fill(self):
        run(self.path, "add", "10", "a", "--date", "2026-01-03", "--category", "food")
        run(self.path, "add", "30", "b", "--date", "2026-02-01", "--category", "rent")
        run(self.path, "add", "20", "c", "--date", "2026-02-05", "--category", "food")
        run(self.path, "add", "5", "d", "--date", "2026-02-06")
        run(self.path, "add", "5", "e", "--date", "2026-02-07", "--category", "bus")

    def test_by_category_lines_and_total(self):
        self.fill()
        code, out, _ = run(self.path, "report", "--by-category")
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), [
            f"{'food':<20}{'30.00':>12}",
            f"{'rent':<20}{'30.00':>12}",
            f"{'bus':<20}{'5.00':>12}",
            f"{'uncategorized':<20}{'5.00':>12}",
            f"{'TOTAL':<20}{'70.00':>12}",
        ])

    def test_by_category_for_one_month(self):
        self.fill()
        out = run(self.path, "report", "--by-category", "--month", "2026-01")[1]
        self.assertEqual(out.splitlines(), [f"{'food':<20}{'10.00':>12}", f"{'TOTAL':<20}{'10.00':>12}"])

    def test_by_category_with_nothing_to_count(self):
        self.fill()
        self.assertEqual(run(self.path, "report", "--by-category", "--month", "2025-12")[1].strip(), "No expenses.")
