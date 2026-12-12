"""Week 4 — Applied statistics: log returns and descriptive statistics.

اجرا:  python3 -m unittest tests.test_week04_statistics -v
این فایل از _validate_prices هفتهٔ ۲ استفاده می‌کند؛ اول هفتهٔ ۲ را کامل کن.
"""

from __future__ import annotations

import math  # noqa: F401

from .week02_returns import _validate_prices  # noqa: F401


def log_returns(prices: list[float]) -> list[float]:
    """Return consecutive log returns: ln(P(t) / P(t-1))."""
    raise NotImplementedError("week 4: log_returns")


def describe(values: list[float], ddof: int = 0) -> tuple[float, float]:
    """Return (mean, standard deviation).

    ddof=0 -> population variance (divide by n)
    ddof=1 -> sample variance (divide by n - 1)

    راهنما: ddof فقط ۰ یا ۱؛ اگر len(values) <= ddof خطا بده؛ nan را رد کن.
    """
    raise NotImplementedError("week 4: describe")
