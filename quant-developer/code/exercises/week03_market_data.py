"""Week 3 — Market data: a row contract and a validator that reports every issue.

Contract for one CSV row (see data/README.md):
    timestamp  ISO-8601 with an explicit timezone offset; normalized to UTC
    open, high, low, close  finite and positive
    volume     finite and non-negative
    source     non-empty identifier

Row numbers are 1-based data rows (the header is not counted).

اجرا:  python3 -m unittest tests.test_week03_market_data -v
کدهای خطا (code) باید دقیقاً این‌ها باشند:
    missing_field, invalid_timestamp, missing_timezone, invalid_number,
    non_positive_price, negative_volume, inconsistent_ohlc,
    duplicate_timestamp, out_of_order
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


def parse_row(raw: dict[str, str], row_number: int) -> tuple[Candle | None, list[Issue]]:
    """Check one row against the contract. Returns (candle or None, issues).

    راهنما:
    - اول فیلدهای خالی را با missing_field گزارش کن و برگرد.
    - datetime.fromisoformat برای timestamp؛ بدون tzinfo → missing_timezone.
      زمان معتبر را با astimezone(timezone.utc) به UTC ببر.
    - float("nan") خطا نمی‌دهد؛ math.isfinite را چک کن.
    - همهٔ مشکلات یک ردیف را جمع کن، نه فقط اولی را.
    - اگر مشکلی بود Candle نساز و None برگردان.
    """
    raise NotImplementedError("week 3: parse_row")


def validate_rows(rows: list[dict[str, str]]) -> tuple[list[Candle], list[Issue]]:
    """Validate every row and the time order between valid rows.

    راهنما:
    - row_number از ۱ شروع می‌شود.
    - timestamp تکراری → duplicate_timestamp؛ زودتر از جدیدترین زمانِ دیده‌شده → out_of_order.
    - ردیف مشکل‌دار را در خروجی candles نگذار، ولی حتماً در issues گزارش کن.
    """
    raise NotImplementedError("week 3: validate_rows")
