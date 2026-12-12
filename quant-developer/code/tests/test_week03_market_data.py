import unittest
from datetime import datetime, timezone

from tests._target import DATA, load

m = load("week03_market_data")


def row(**overrides):
    base = {
        "timestamp": "2024-01-01T00:00:00+00:00",
        "open": "100", "high": "101", "low": "99", "close": "100.5",
        "volume": "1000", "source": "synthetic",
    }
    base.update(overrides)
    return base


def codes(issues):
    return [issue.code for issue in issues]


class ParseRowTests(unittest.TestCase):
    def test_valid_row(self):
        candle, issues = m.parse_row(row(), 1)
        self.assertEqual(issues, [])
        self.assertEqual(candle.close, 100.5)
        self.assertEqual(candle.timestamp, datetime(2024, 1, 1, tzinfo=timezone.utc))

    def test_normalizes_timezone_to_utc(self):
        candle, _ = m.parse_row(row(timestamp="2024-01-01T03:30:00+03:30"), 1)
        self.assertEqual(candle.timestamp, datetime(2024, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(candle.timestamp.utcoffset().total_seconds(), 0)

    def test_issue_codes(self):
        cases = {
            "missing_field": row(close=""),
            "invalid_timestamp": row(timestamp="yesterday"),
            "missing_timezone": row(timestamp="2024-01-01T00:00:00"),
            "invalid_number": row(volume="lots"),
            "non_positive_price": row(low="0"),
            "negative_volume": row(volume="-1"),
            "inconsistent_ohlc": row(close="105"),
        }
        for expected, raw in cases.items():
            with self.subTest(expected=expected):
                candle, issues = m.parse_row(raw, 7)
                self.assertIsNone(candle)
                self.assertIn(expected, codes(issues))
                self.assertTrue(all(issue.row_number == 7 for issue in issues))

    def test_nan_is_not_a_valid_number(self):
        _, issues = m.parse_row(row(open="nan"), 1)
        self.assertIn("invalid_number", codes(issues))

    def test_zero_volume_is_valid(self):
        candle, issues = m.parse_row(row(volume="0"), 1)
        self.assertEqual(issues, [])
        self.assertEqual(candle.volume, 0)


class ValidateRowsTests(unittest.TestCase):
    def test_clean_file_has_no_issues(self):
        candles, issues = m.validate_rows(m.read_csv(DATA / "prices_clean.csv"))
        self.assertEqual(issues, [])
        self.assertEqual(len(candles), 30)

    def test_duplicate_and_out_of_order_are_reported_not_dropped_silently(self):
        rows = [
            row(timestamp="2024-01-02T00:00:00+00:00"),
            row(timestamp="2024-01-02T00:00:00+00:00"),
            row(timestamp="2024-01-01T00:00:00+00:00"),
        ]
        candles, issues = m.validate_rows(rows)
        self.assertEqual(len(candles), 1)
        self.assertEqual([(i.row_number, i.code) for i in issues],
                         [(2, "duplicate_timestamp"), (3, "out_of_order")])

    def test_dirty_file_finds_every_planted_issue(self):
        candles, issues = m.validate_rows(m.read_csv(DATA / "prices_dirty.csv"))
        found = {(issue.row_number, issue.code) for issue in issues}
        expected = {
            (4, "missing_timezone"),
            (6, "non_positive_price"),
            (8, "negative_volume"),
            (10, "inconsistent_ohlc"),
            (12, "missing_field"),
            (14, "duplicate_timestamp"),
            (17, "out_of_order"),
        }
        self.assertTrue(expected <= found, f"missing: {expected - found}")
        self.assertEqual(len(candles), 10)


if __name__ == "__main__":
    unittest.main()
