"""Week 3 — Market data: a row contract and a validator that reports every issue.

Contract for one CSV row (see data/README.md):
    timestamp  ISO-8601 with an explicit timezone offset; normalized to UTC
    open, high, low, close  finite and positive
    volume     finite and non-negative
    source     non-empty identifier

Row numbers are 1-based data rows (the header is not counted).
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ("timestamp", "open", "high", "low", "close", "volume", "source")
PRICE_FIELDS = ("open", "high", "low", "close")


@dataclass(frozen=True)
class Candle:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    source: str


@dataclass(frozen=True)
class Issue:
    row_number: int
    code: str
    message: str


def read_csv(path: str | Path) -> list[dict[str, str]]:
    """Read raw rows as strings. No cleaning happens here."""
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _parse_number(value: str) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def parse_row(raw: dict[str, str], row_number: int) -> tuple[Candle | None, list[Issue]]:
    """Check one row against the contract. Returns (candle or None, issues)."""
    issues: list[Issue] = []

    for field in FIELDS:
        if not (raw.get(field) or "").strip():
            issues.append(Issue(row_number, "missing_field", f"{field} is empty"))
    if issues:
        return None, issues

    timestamp: datetime | None = None
    try:
        parsed = datetime.fromisoformat(raw["timestamp"].strip())
    except ValueError:
        issues.append(Issue(row_number, "invalid_timestamp", "timestamp is not ISO-8601"))
    else:
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            issues.append(Issue(row_number, "missing_timezone", "timestamp has no timezone"))
        else:
            timestamp = parsed.astimezone(timezone.utc)

    numbers: dict[str, float] = {}
    for field in (*PRICE_FIELDS, "volume"):
        number = _parse_number(raw[field])
        if number is None:
            issues.append(Issue(row_number, "invalid_number", f"{field} is not a finite number"))
        else:
            numbers[field] = number

    for field in PRICE_FIELDS:
        if field in numbers and numbers[field] <= 0:
            issues.append(Issue(row_number, "non_positive_price", f"{field} must be positive"))
    if "volume" in numbers and numbers["volume"] < 0:
        issues.append(Issue(row_number, "negative_volume", "volume must be non-negative"))

    if all(field in numbers for field in PRICE_FIELDS):
        low, high = numbers["low"], numbers["high"]
        if not (low <= numbers["open"] <= high and low <= numbers["close"] <= high):
            issues.append(Issue(row_number, "inconsistent_ohlc", "open/close must lie in [low, high]"))

    if issues or timestamp is None:
        return None, issues

    candle = Candle(
        timestamp=timestamp,
        open=numbers["open"],
        high=numbers["high"],
        low=numbers["low"],
        close=numbers["close"],
        volume=numbers["volume"],
        source=raw["source"].strip(),
    )
    return candle, []


def validate_rows(rows: list[dict[str, str]]) -> tuple[list[Candle], list[Issue]]:
    """Validate every row and the time order between valid rows.

    Nothing is dropped silently: every rejected row appears in the issues list.
    Duplicates and out-of-order rows are reported, not resolved — resolving them
    needs a documented policy (lesson 3).
    """
    candles: list[Candle] = []
    issues: list[Issue] = []
    seen: set[datetime] = set()
    latest: datetime | None = None

    for row_number, raw in enumerate(rows, start=1):
        candle, row_issues = parse_row(raw, row_number)
        issues.extend(row_issues)
        if candle is None:
            continue
        if candle.timestamp in seen:
            issues.append(Issue(row_number, "duplicate_timestamp", f"{candle.timestamp.isoformat()} already seen"))
            continue
        if latest is not None and candle.timestamp < latest:
            issues.append(Issue(row_number, "out_of_order", f"{candle.timestamp.isoformat()} is earlier than a previous row"))
            continue
        seen.add(candle.timestamp)
        latest = candle.timestamp
        candles.append(candle)

    return candles, issues
