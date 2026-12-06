import unittest

from ledger.money import format_cents, parse_amount


class MoneyTest(unittest.TestCase):
    def test_parse_amount(self):
        self.assertEqual(parse_amount("12"), 1200)
        self.assertEqual(parse_amount("12.5"), 1250)
        self.assertEqual(parse_amount("0.07"), 7)

    def test_parse_rejects_bad_amounts(self):
        for text in ("", "abc", "-3", "1.234", "0", "0.00"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_amount(text)

    def test_format_cents(self):
        self.assertEqual(format_cents(1250), "12.50")
        self.assertEqual(format_cents(7), "0.07")
