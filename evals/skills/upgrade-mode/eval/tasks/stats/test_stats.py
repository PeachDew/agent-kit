import unittest

from stats import median


class MedianTest(unittest.TestCase):
    def test_sorted_input(self):
        self.assertEqual(median([1, 2, 3, 4, 5]), 3)
        self.assertEqual(median([1, 2, 3, 4]), 2.5)

    def test_unsorted_input(self):
        self.assertEqual(median([5, 1, 4, 2, 3]), 3)
        self.assertEqual(median([4, 1, 3, 2]), 2.5)


if __name__ == "__main__":
    unittest.main()
