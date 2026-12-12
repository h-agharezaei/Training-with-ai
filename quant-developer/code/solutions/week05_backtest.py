"""Week 5 — A minimal, time-ordered backtest (educational, not a trading signal).

Timing rule:
    positions[t] is decided using information available at the close of bar t.
    With lag=1 it is executed at the close of bar t+1, so it first earns the
    return from close t+1 to close t+2. lag=0 means "trade at the same close
    the decision was made on" — the shortcut lesson 5 warns about.

Costs:
    cost_rate * |position change| is charged when a new position becomes active.
"""

from __future__ import annotations

from .week02_returns import _validate_prices, simple_returns


def _held_position(positions: list[float], bar: int, lag: int) -> float:
    """Position active over the return from close bar-1 to close bar."""
    decision_bar = bar - 1 - lag
    return positions[decision_bar] if decision_bar >= 0 else 0.0


def run_backtest(
    closes: list[float],
    positions: list[float],
    cost_rate: float = 0.0,
    lag: int = 1,
    initial_equity: float = 1.0,
) -> list[float]:
    """Return the equity curve, one value per close."""
    _validate_prices(closes)
    if len(positions) != len(closes):
        raise ValueError("positions and closes must have the same length")
    if any(not -1.0 <= position <= 1.0 for position in positions):
        raise ValueError("positions must be in [-1, 1]")
    if lag < 0:
        raise ValueError("lag must be non-negative")
    if cost_rate < 0:
        raise ValueError("cost_rate must be non-negative")
    if initial_equity <= 0:
        raise ValueError("initial_equity must be positive")

    returns = simple_returns(closes)
    equity = [initial_equity]
    previous_position = 0.0
    for bar in range(1, len(closes)):
        position = _held_position(positions, bar, lag)
        cost = cost_rate * abs(position - previous_position)
        equity.append(equity[-1] * (1 + position * returns[bar - 1] - cost))
        previous_position = position
    return equity
