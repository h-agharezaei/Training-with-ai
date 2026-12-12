"""Week 5 — A minimal, time-ordered backtest (educational, not a trading signal).

Timing rule:
    positions[t] is decided using information available at the close of bar t.
    With lag=1 it is executed at the close of bar t+1, so it first earns the
    return from close t+1 to close t+2. lag=0 means "trade at the same close
    the decision was made on" — the shortcut lesson 5 warns about.

Costs:
    cost_rate * |position change| is charged when a new position becomes active.

اجرا:  python3 -m unittest tests.test_week05_backtest -v
"""

from __future__ import annotations

from .week02_returns import _validate_prices, simple_returns  # noqa: F401


def run_backtest(
    closes: list[float],
    positions: list[float],
    cost_rate: float = 0.0,
    lag: int = 1,
    initial_equity: float = 1.0,
) -> list[float]:
    """Return the equity curve, one value per close (equity[0] == initial_equity).

    راهنما:
    - پوزیشنِ فعال روی بازدهِ «close[bar-1] → close[bar]» برابر positions[bar - 1 - lag] است
      (اگر این index منفی بود، پوزیشن صفر است).
    - equity[bar] = equity[bar-1] * (1 + position * return - cost_rate * |position - previous_position|)
    - ورودی نامعتبر (طول متفاوت، پوزیشن خارج از [-1, 1]، lag یا cost منفی) → ValueError
    """
    raise NotImplementedError("week 5: run_backtest")
