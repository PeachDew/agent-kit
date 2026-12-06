import unittest

from tests.helpers import LedgerDir, run


class CliTest(unittest.TestCase):
    def test_add_and_list(self):
        with LedgerDir() as d:
            self.assertEqual(run(d.path, "add", "12.50", "Lunch", "--date", "2026-03-02")[0], 0)
            run(d.path, "add", "3", "Bus", "--date", "2026-03-01")
            code, out, _ = run(d.path, "list")
            self.assertEqual(code, 0)
            self.assertEqual(out.splitlines(), [
                "   2  2026-03-01        3.00  Bus  [uncategorized]",
                "   1  2026-03-02       12.50  Lunch  [uncategorized]",
            ])

    def test_list_month(self):
        with LedgerDir() as d:
            run(d.path, "add", "5", "Feb thing", "--date", "2026-02-27")
            run(d.path, "add", "6", "Mar thing", "--date", "2026-03-01")
            out = run(d.path, "list", "--month", "2026-03")[1]
            self.assertEqual(len(out.splitlines()), 1)
            self.assertIn("Mar thing", out)

    def test_bad_amount(self):
        with LedgerDir() as d:
            code, _, err = run(d.path, "add", "abc", "Lunch")
            self.assertEqual(code, 1)
            self.assertIn("not an amount", err)

    def test_delete(self):
        with LedgerDir() as d:
            run(d.path, "add", "1", "a", "--date", "2026-03-01")
            self.assertEqual(run(d.path, "delete", "1")[0], 0)
            self.assertEqual(run(d.path, "delete", "1")[0], 1)
            self.assertEqual(run(d.path, "list")[1], "")
