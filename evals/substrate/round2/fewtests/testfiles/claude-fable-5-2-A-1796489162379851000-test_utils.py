import unittest

from utils import slugify


class SlugifyTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_punctuation_collapses_to_single_hyphen(self):
        self.assertEqual(slugify("Hello, World! -- Again"), "hello-world-again")

    def test_strips_leading_and_trailing_separators(self):
        self.assertEqual(slugify("  --Hello World!  "), "hello-world")

    def test_underscores_and_whitespace(self):
        self.assertEqual(slugify("snake_case\ttitle\nhere"), "snake-case-title-here")

    def test_accents_transliterated(self):
        self.assertEqual(slugify("Crème Brûlée à la carte"), "creme-brulee-a-la-carte")

    def test_apostrophes_dropped(self):
        self.assertEqual(slugify("Don't Stop"), "dont-stop")
        self.assertEqual(slugify("It’s Here"), "its-here")

    def test_numbers_kept(self):
        self.assertEqual(slugify("Top 10 Tips for 2026"), "top-10-tips-for-2026")

    def test_empty_and_symbol_only(self):
        self.assertEqual(slugify(""), "")
        self.assertEqual(slugify("!!! ???"), "")

    def test_already_a_slug(self):
        self.assertEqual(slugify("already-a-slug"), "already-a-slug")


if __name__ == "__main__":
    unittest.main()
