import random
import unittest

from tests._target import load

m = load("week09_performance")


class RollingMeanTests(unittest.TestCase):
    def test_known_values(self):
        self.assertEqual(m.rolling_mean_fast([1, 2, 3, 4, 5], 2), [1.5, 2.5, 3.5, 4.5])

    def test_window_equal_to_length(self):
        self.assertEqual(m.rolling_mean_fast([2, 4, 6], 3), [4.0])

    def test_matches_reference_on_random_input(self):
        rng = random.Random(42)
        values = [rng.uniform(-1, 1) for _ in range(2_000)]
        for window in (1, 7, 50, 2_000):
            with self.subTest(window=window):
                fast = m.rolling_mean_fast(values, window)
                naive = m.rolling_mean_naive(values, window)
                self.assertEqual(len(fast), len(naive))
                for got, want in zip(fast, naive):
                    self.assertAlmostEqual(got, want, places=9)

    def test_rejects_bad_window(self):
        for window in (0, -1, 4):
            with self.subTest(window=window), self.assertRaises(ValueError):
                m.rolling_mean_fast([1, 2, 3], window)


if __name__ == "__main__":
    unittest.main()
