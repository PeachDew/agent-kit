import unittest

from utils import slugify


class SlugifyTests(unittest.TestCase):
    def test_lowercases_and_hyphenates_words(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_collapses_runs_of_separators(self):
        self.assertEqual(slugify("Hello,   World -- again!"), "hello-world-again")

    def test_strips_leading_and_trailing_separators(self):
        self.assertEqual(slugify("  --Hello World!  "), "hello-world")

    def test_keeps_digits(self):
        self.assertEqual(slugify("Top 10 Tips for 2024"), "top-10-tips-for-2024")

    def test_underscores_become_hyphens(self):
        self.assertEqual(slugify("snake_case_title"), "snake-case-title")

    def test_folds_accents_to_ascii(self):
        self.assertEqual(slugify("Crème Brûlée"), "creme-brulee")

    def test_empty_string(self):
        self.assertEqual(slugify(""), "")

    def test_no_alphanumerics_gives_empty_slug(self):
        self.assertEqual(slugify("!!! ???"), "")


if __name__ == "__main__":
    unittest.main()
