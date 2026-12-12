"""Week 9 — Performance: same output, fewer passes over the data.

Run the benchmark from the code/ folder:
    python -m solutions.week09_performance
"""

from __future__ import annotations

from timeit import timeit


def rolling_mean_naive(values: list[float], window: int) -> list[float]:
    """Reference implementation: O(n * window). Do not change it."""
    if window <= 0:
        raise ValueError("window must be positive")
    if window > len(values):
        raise ValueError("window cannot be longer than values")
    return [sum(values[end - window:end]) / window for end in range(window, len(values) + 1)]


def rolling_mean_fast(values: list[float], window: int) -> list[float]:
    """Same output as rolling_mean_naive, in O(n) using a running sum."""
    if window <= 0:
        raise ValueError("window must be positive")
    if window > len(values):
        raise ValueError("window cannot be longer than values")
    running = sum(values[:window])
    result = [running / window]
    for end in range(window, len(values)):
        running += values[end] - values[end - window]
        result.append(running / window)
    return result


def benchmark(size: int = 20_000, window: int = 50, number: int = 5) -> None:
    values = [float(i % 97) for i in range(size)]
    for name, func in (("naive", rolling_mean_naive), ("fast", rolling_mean_fast)):
        elapsed = timeit(lambda: func(values, window), number=number)
        print(f"{name:>5}: {elapsed / number * 1000:8.2f} ms per run (size={size}, window={window})")


if __name__ == "__main__":
    benchmark()
