import unittest

from utils import slugify


class SlugifyTest(unittest.TestCase):
    def test_lowercases_and_hyphenates_words(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_collapses_punctuation_and_whitespace_runs(self):
        self.assertEqual(slugify("Hello,   World! -- Again"), "hello-world-again")

    def test_strips_leading_and_trailing_separators(self):
        self.assertEqual(slugify("  --Hello World!  "), "hello-world")

    def test_keeps_digits(self):
        self.assertEqual(slugify("Top 10 Tips for 2026"), "top-10-tips-for-2026")

    def test_underscores_become_hyphens(self):
        self.assertEqual(slugify("snake_case_title"), "snake-case-title")

    def test_strips_accents(self):
        self.assertEqual(slugify("Crème Brûlée"), "creme-brulee")

    def test_drops_characters_without_ascii_equivalent(self):
        self.assertEqual(slugify("日本語 title"), "title")

    def test_empty_and_symbol_only_titles_give_empty_slug(self):
        self.assertEqual(slugify(""), "")
        self.assertEqual(slugify("!!! ???"), "")


if __name__ == "__main__":
    unittest.main()
