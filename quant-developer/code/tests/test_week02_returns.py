import unittest

from tests._target import load

m = load("week02_returns")


class SimpleReturnsTests(unittest.TestCase):
    def test_consecutive_returns(self):
        result = m.simple_returns([100, 110, 99])
        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 0.1)
        self.assertAlmostEqual(result[1], -0.1)

    def test_lesson_exercise_50_to_55(self):
        self.assertAlmostEqual(m.simple_returns([50, 55])[0], 0.1)

    def test_rejects_empty_and_single_price(self):
        for prices in ([], [100]):
            with self.subTest(prices=prices), self.assertRaises(ValueError):
                m.simple_returns(prices)

    def test_rejects_invalid_prices(self):
        for prices in ([100, 0], [100, -5], [100, "110"], [100, float("nan")], [100, float("inf")], [100, True]):
            with self.subTest(prices=prices), self.assertRaises(ValueError):
                m.simple_returns(prices)


class CumulativeReturnTests(unittest.TestCase):
    def test_first_to_last(self):
        self.assertAlmostEqual(m.cumulative_return([100, 110, 99]), -0.01)

    def test_matches_compounded_simple_returns(self):
        prices = [100, 104, 98, 101.5, 107]
        compounded = 1.0
        for r in m.simple_returns(prices):
            compounded *= 1 + r
        self.assertAlmostEqual(m.cumulative_return(prices), compounded - 1)

    def test_rejects_invalid_input(self):
        for prices in ([100], [100, 0]):
            with self.subTest(prices=prices), self.assertRaises(ValueError):
                m.cumulative_return(prices)


if __name__ == "__main__":
    unittest.main()
