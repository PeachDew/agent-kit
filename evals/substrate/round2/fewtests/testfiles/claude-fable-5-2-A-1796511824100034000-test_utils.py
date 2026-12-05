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
        ("--dashes -- everywhere--", "dashes-everywhere"),
        ("Café Crème Brûlée", "cafe-creme-brulee"),
        ("Don't Stop", "dont-stop"),
        ("Don’t Stop", "dont-stop"),
        ("Top 10 Tips for 2026", "top-10-tips-for-2026"),
        ("", ""),
        ("!!!", ""),
    ]

    def test_slugify(self):
        for title, expected in self.CASES:
            with self.subTest(title=title):
                self.assertEqual(slugify(title), expected)


if __name__ == "__main__":
    unittest.main()
