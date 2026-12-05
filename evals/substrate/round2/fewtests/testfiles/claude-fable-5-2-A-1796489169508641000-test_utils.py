import unittest

from utils import slugify


class SlugifyTests(unittest.TestCase):
    CASES = [
        ("Hello World", "hello-world"),
        ("  Leading and trailing  ", "leading-and-trailing"),
        ("Multiple   spaces\tand\nnewlines", "multiple-spaces-and-newlines"),
        ("Hello, World! (2026)", "hello-world-2026"),
        ("snake_case and--dashes", "snake-case-and-dashes"),
        ("Crème Brûlée", "creme-brulee"),
        ("Don't Stop", "dont-stop"),
        ("Don’t Stop", "dont-stop"),
        ("already-a-slug", "already-a-slug"),
        ("Top 10 Tips", "top-10-tips"),
        ("", ""),
        ("!!!", ""),
        ("日本語", ""),
    ]

    def test_slugify(self):
        for title, expected in self.CASES:
            with self.subTest(title=title):
                self.assertEqual(slugify(title), expected)


if __name__ == "__main__":
    unittest.main()
