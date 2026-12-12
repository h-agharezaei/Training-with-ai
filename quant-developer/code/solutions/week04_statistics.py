"""Week 4 — Applied statistics: log returns and descriptive statistics."""

from __future__ import annotations

import math

from .week02_returns import _validate_prices


def log_returns(prices: list[float]) -> list[float]:
    """Return consecutive log returns: ln(P(t) / P(t-1))."""
    _validate_prices(prices)
    return [math.log(current / previous) for previous, current in zip(prices, prices[1:])]


def describe(values: list[float], ddof: int = 0) -> tuple[float, float]:
    """Return (mean, standard deviation).

    ddof=0 -> population variance (divide by n)
    ddof=1 -> sample variance (divide by n - 1)
    """
    if ddof not in (0, 1):
        raise ValueError("ddof must be 0 (population) or 1 (sample)")
    if len(values) <= ddof:
        raise ValueError(f"At least {ddof + 1} value(s) required for ddof={ddof}")
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"Value at index {index} must be a finite number")

    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - ddof)
    return mean, math.sqrt(variance)
