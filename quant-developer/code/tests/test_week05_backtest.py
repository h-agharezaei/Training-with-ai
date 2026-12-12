import unittest

from tests._target import load

m = load("week05_backtest")

CLOSES = [100, 110, 121, 108.9, 119.79]  # returns: +10%, +10%, -10%, +10%


class RunBacktestTests(unittest.TestCase):
    def test_flat_positions_keep_equity_constant(self):
        self.assertEqual(m.run_backtest(CLOSES, [0] * 5), [1.0] * 5)

    def test_lag_one_starts_earning_two_bars_after_the_decision(self):
        equity = m.run_backtest(CLOSES, [1, 1, 1, 1, 1], lag=1)
        expected = [1.0, 1.0, 1.1, 0.99, 1.089]
        for got, want in zip(equity, expected):
            self.assertAlmostEqual(got, want)

    def test_lag_zero_earns_the_next_return_immediately(self):
        equity = m.run_backtest(CLOSES, [1, 1, 1, 1, 1], lag=0)
        self.assertAlmostEqual(equity[1], 1.1)

    def test_a_decision_cannot_change_equity_before_it_is_executed(self):
        # The decision at bar 2 is executed at bar 3 (lag=1) and first earns
        # the return into bar 4. Equity up to bar 3 must not depend on it.
        base = m.run_backtest(CLOSES, [1, 0, 1, 0, 0], lag=1)
        changed = m.run_backtest(CLOSES, [1, 0, -1, 0, 0], lag=1)
        self.assertEqual(base[:4], changed[:4])
        self.assertNotEqual(base[4], changed[4])

    def test_lag_zero_lets_the_same_decision_act_one_bar_earlier(self):
        base = m.run_backtest(CLOSES, [1, 0, 1, 0, 0], lag=0)
        changed = m.run_backtest(CLOSES, [1, 0, -1, 0, 0], lag=0)
        self.assertEqual(base[:3], changed[:3])
        self.assertNotEqual(base[3], changed[3])

    def test_costs_are_charged_on_position_changes(self):
        no_cost = m.run_backtest(CLOSES, [1, 1, 1, 1, 1], cost_rate=0.0)
        with_cost = m.run_backtest(CLOSES, [1, 1, 1, 1, 1], cost_rate=0.01)
        self.assertAlmostEqual(with_cost[2], no_cost[2] - 0.01)
        self.assertAlmostEqual(with_cost[3] / with_cost[2], no_cost[3] / no_cost[2])

    def test_rejects_invalid_arguments(self):
        cases = [
            dict(closes=CLOSES, positions=[1, 1]),
            dict(closes=CLOSES, positions=[2, 0, 0, 0, 0]),
            dict(closes=CLOSES, positions=[0] * 5, lag=-1),
            dict(closes=CLOSES, positions=[0] * 5, cost_rate=-0.1),
            dict(closes=[100, 0, 1, 1, 1], positions=[0] * 5),
        ]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                m.run_backtest(**kwargs)


if __name__ == "__main__":
    unittest.main()
