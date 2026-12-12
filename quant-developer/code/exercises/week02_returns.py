"""Week 2 — Python basics: simple returns with explicit validation.

اجرا:  python3 -m unittest tests.test_week02_returns -v
"""

from __future__ import annotations

import math  # noqa: F401  (به آن نیاز پیدا می‌کنی)


def _validate_prices(prices: list[float], minimum: int = 2) -> None:
    """Raise ValueError unless prices has >= minimum finite, positive numbers.

    راهنما:
    - طول کمتر از minimum → ValueError
    - bool را عدد حساب نکن (True در Python یک int است!)
    - رشته، صفر، منفی، nan و inf → ValueError
    - در پیام خطا شمارهٔ index را بیاور.
    """
    raise NotImplementedError("week 2: _validate_prices")


def simple_returns(prices: list[float]) -> list[float]:
    """Return consecutive simple returns: P(t) / P(t-1) - 1.

    راهنما: اول _validate_prices را صدا بزن، بعد zip(prices, prices[1:]).
    """
    raise NotImplementedError("week 2: simple_returns")


def cumulative_return(prices: list[float]) -> float:
    """Return the total simple return from the first to the last price."""
    raise NotImplementedError("week 2: cumulative_return")
