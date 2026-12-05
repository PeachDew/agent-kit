import unittest

from utils import slugify


class SlugifyTests(unittest.TestCase):
    CASES = [
        ("Hello World", "hello-world"),
        ("  Leading and trailing  ", "leading-and-trailing"),
        ("Hello, World!", "hello-world"),
        ("multiple   spaces\tand\nnewlines", "multiple-spaces-and-newlines"),
        ("already-a-slug", "already-a-slug"),
        ("snake_case_title", "snake-case-title"),
        ("--weird -- separators--", "weird-separators"),
        ("Top 10 Tips for 2024", "top-10-tips-for-2024"),
        ("Café Crème brûlée", "cafe-creme-brulee"),
        ("Don't Stop", "dont-stop"),
        ("Don’t Stop", "dont-stop"),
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
