import unittest

from tests._target import load

m = load("week06_risk")


class DrawdownTests(unittest.TestCase):
    def test_lesson_example(self):
        self.assertAlmostEqual(m.max_drawdown([100, 110, 99, 120]), 0.1)

    def test_series_is_zero_at_new_peaks(self):
        series = m.drawdown_series([100, 110, 99, 120])
        self.assertEqual(len(series), 4)
        self.assertAlmostEqual(series[0], 0.0)
        self.assertAlmostEqual(series[1], 0.0)
        self.assertAlmostEqual(series[2], -0.1)
        self.assertAlmostEqual(series[3], 0.0)

    def test_rising_series_has_no_drawdown(self):
        self.assertEqual(m.max_drawdown([100, 101, 102]), 0.0)

    def test_uses_the_largest_drop_not_the_last(self):
        self.assertAlmostEqual(m.max_drawdown([100, 50, 200, 180]), 0.5)

    def test_rejects_invalid_equity(self):
        for equity in ([], [100, 0], [100, -1], [100, float("nan")]):
            with self.subTest(equity=equity), self.assertRaises(ValueError):
                m.max_drawdown(equity)


if __name__ == "__main__":
    unittest.main()
