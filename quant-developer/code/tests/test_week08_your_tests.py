"""Week 8 exercise: write the tests yourself.

Lesson 8 asks for one normal test and two boundary tests for timestamp
validation. Replace each skipTest(...) with a real test that uses
`m.parse_row` or `m.validate_rows`, then run:

    python -m unittest tests.test_week08_your_tests -v
"""

import unittest

from tests._target import load

m = load("week03_market_data")


class TimestampValidationTests(unittest.TestCase):
    def test_valid_timestamp_is_accepted(self):
        self.skipTest("TODO: a row with a valid ISO-8601 timestamp and timezone produces no issues")

    def test_missing_timestamp_is_reported(self):
        self.skipTest("TODO: an empty timestamp produces a missing_field issue with the right row number")

    def test_repeated_or_earlier_timestamp_is_reported(self):
        self.skipTest("TODO: two rows with the same (or decreasing) timestamp produce the matching issue")


if __name__ == "__main__":
    unittest.main()
