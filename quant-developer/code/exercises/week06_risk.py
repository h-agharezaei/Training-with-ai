"""Week 6 — Risk: drawdown from an equity path.

اجرا:  python3 -m unittest tests.test_week06_risk -v
"""

from __future__ import annotations

import math  # noqa: F401


def drawdown_series(equity: list[float]) -> list[float]:
    """Return equity(t) / running_peak(t) - 1 for every point (always <= 0)."""
    raise NotImplementedError("week 6: drawdown_series")


def max_drawdown(equity: list[float]) -> float:
    """Return the largest peak-to-trough drop as a positive fraction (0.1 = 10%)."""
    raise NotImplementedError("week 6: max_drawdown")
