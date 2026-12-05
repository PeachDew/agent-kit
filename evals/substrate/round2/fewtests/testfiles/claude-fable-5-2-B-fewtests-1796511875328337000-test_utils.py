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

    def test_accented_characters_reduce_to_ascii(self):
        self.assertEqual(slugify("Café Déjà Vu"), "cafe-deja-vu")

    def test_characters_without_ascii_equivalent_are_dropped(self):
        self.assertEqual(slugify("日本語 title"), "title")

    def test_empty_and_symbol_only_input_give_empty_slug(self):
        self.assertEqual(slugify(""), "")
        self.assertEqual(slugify("!!! ???"), "")


if __name__ == "__main__":
    unittest.main()
