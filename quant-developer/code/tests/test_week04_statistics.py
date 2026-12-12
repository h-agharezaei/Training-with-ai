import math
import unittest

from tests._target import load

m = load("week04_statistics")


class LogReturnsTests(unittest.TestCase):
    def test_known_values(self):
        result = m.log_returns([100, 105])
        self.assertAlmostEqual(result[0], math.log(1.05))

    def test_log_returns_add_up_over_time(self):
        prices = [100, 104, 98, 101.5, 107]
        self.assertAlmostEqual(sum(m.log_returns(prices)), math.log(107 / 100))

    def test_rejects_invalid_prices(self):
        for prices in ([100], [100, 0], [100, float("nan")]):
            with self.subTest(prices=prices), self.assertRaises(ValueError):
                m.log_returns(prices)


class DescribeTests(unittest.TestCase):
    def test_lesson_example_population(self):
        mean, std = m.describe([0.01, -0.02, 0.03])
        self.assertAlmostEqual(mean, 0.006666666, places=8)
        self.assertAlmostEqual(std, 0.020548046, places=8)

    def test_sample_std_uses_n_minus_one(self):
        _, population = m.describe([2, 4, 4, 4, 5, 5, 7, 9], ddof=0)
        _, sample = m.describe([2, 4, 4, 4, 5, 5, 7, 9], ddof=1)
        self.assertAlmostEqual(population, 2.0)
        self.assertAlmostEqual(sample, math.sqrt(32 / 7))

    def test_rejects_empty_and_too_short_samples(self):
        with self.assertRaises(ValueError):
            m.describe([])
        with self.assertRaises(ValueError):
            m.describe([0.01], ddof=1)

    def test_rejects_bad_values_and_ddof(self):
        with self.assertRaises(ValueError):
            m.describe([0.01, float("nan")])
        with self.assertRaises(ValueError):
            m.describe([0.01, 0.02], ddof=2)


if __name__ == "__main__":
    unittest.main()
