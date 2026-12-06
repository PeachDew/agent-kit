import unittest

from tests.helpers import LedgerDir, run


class ReportTest(unittest.TestCase):
    def test_monthly_report(self):
        with LedgerDir() as d:
            run(d.path, "add", "10", "a", "--date", "2026-01-03")
            run(d.path, "add", "2.50", "b", "--date", "2026-01-20")
            run(d.path, "add", "4", "c", "--date", "2026-02-01")
            out = run(d.path, "report")[1]
            self.assertEqual(out.splitlines(), [
                "2026-01          12.50",
                "2026-02           4.00",
                "TOTAL            16.50",
            ])

    def test_empty_report(self):
        with LedgerDir() as d:
            self.assertEqual(run(d.path, "report")[1].strip(), "No expenses.")
