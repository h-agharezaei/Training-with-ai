"""Week 6 — Risk: drawdown from an equity path."""

from __future__ import annotations

import math


def drawdown_series(equity: list[float]) -> list[float]:
    """Return equity(t) / running_peak(t) - 1 for every point (always <= 0)."""
    if not equity:
        raise ValueError("Equity series cannot be empty")
    if any(not math.isfinite(value) or value <= 0 for value in equity):
        raise ValueError("Equity values must be finite and positive")

    peak = equity[0]
    result = []
    for value in equity:
        peak = max(peak, value)
        result.append(value / peak - 1)
    return result


def max_drawdown(equity: list[float]) -> float:
    """Return the largest peak-to-trough drop as a positive fraction (0.1 = 10%)."""
    return abs(min(drawdown_series(equity)))
