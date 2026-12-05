import unittest

from utils import slugify


class SlugifyTest(unittest.TestCase):
    def test_lowercases_and_hyphenates_words(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_collapses_runs_of_separators(self):
        self.assertEqual(slugify("a  --  b__c"), "a-b-c")

    def test_strips_leading_and_trailing_separators(self):
        self.assertEqual(slugify("  Hello, World!  "), "hello-world")

    def test_keeps_digits(self):
        self.assertEqual(slugify("Top 10 Tips for 2026"), "top-10-tips-for-2026")

    def test_treats_apostrophe_as_separator(self):
        self.assertEqual(slugify("Don't Stop"), "don-t-stop")

    def test_reduces_accented_letters_to_ascii(self):
        self.assertEqual(slugify("Crème Brûlée"), "creme-brulee")

    def test_non_latin_text_yields_empty_slug(self):
        self.assertEqual(slugify("日本語"), "")

    def test_empty_and_punctuation_only(self):
        self.assertEqual(slugify(""), "")
        self.assertEqual(slugify("!!!"), "")


if __name__ == "__main__":
    unittest.main()
