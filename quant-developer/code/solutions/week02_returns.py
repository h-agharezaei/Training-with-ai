"""Week 2 — Python basics: simple returns with explicit validation."""

from __future__ import annotations

import math


def _validate_prices(prices: list[float], minimum: int = 2) -> None:
    if len(prices) < minimum:
        raise ValueError(f"At least {minimum} prices are required")
    for index, price in enumerate(prices):
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            raise ValueError(f"Price at index {index} must be numeric")
        if not math.isfinite(price) or price <= 0:
            raise ValueError(f"Price at index {index} must be finite and positive")


def simple_returns(prices: list[float]) -> list[float]:
    """Return consecutive simple returns: P(t) / P(t-1) - 1."""
    _validate_prices(prices)
    return [current / previous - 1 for previous, current in zip(prices, prices[1:])]


def cumulative_return(prices: list[float]) -> float:
    """Return the total simple return from the first to the last price."""
    _validate_prices(prices)
    return prices[-1] / prices[0] - 1
