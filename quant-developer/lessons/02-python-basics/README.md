# درس ۲: پایه‌های Python برای کار کمی

## هدف‌ها

- خواندن و نوشتن تابع‌های کوچک و قابل‌آزمون
- استفاده از list برای سری قیمت و کنترل ورودی نامعتبر
- گزارش خطا به‌جای برگرداندن نتیجهٔ گمراه‌کننده

## مفهوم‌های اصلی

- **متغیر** نامی برای داده است؛ نام‌هایی مثل `prices` از `x` گویا‌ترند.
- **list** برای نگهداری ترتیب‌دار چند مقدار مناسب است؛ **dict** مقدارها را با کلید نام‌دار می‌کند.
- **تابع** یک کار مشخص را انجام می‌دهد و بهتر است ورودی، خروجی و خطاهایش روشن باشند.
- **استثنا** مثل `ValueError` خطا را صریح می‌کند. در این درس خطا را پنهان نمی‌کنیم و مقدار ساختگی برنمی‌گردانیم.
- **آزمون** رفتار مورد انتظار را با ورودی نمونه بررسی می‌کند.

## مثال: بازده سادهٔ پی‌درپی

برای دو قیمت مثبت، بازده ساده برابر است با:

`قیمت جدید / قیمت قبلی - 1`

```python
import math

def simple_returns(prices):
    if len(prices) < 2:
        raise ValueError("At least two prices are required")

    for price in prices:
        if not isinstance(price, (int, float)):
            raise ValueError("Prices must be numeric")
        if not math.isfinite(price) or price <= 0:
            raise ValueError("Prices must be finite and positive")

    return [
        current / previous - 1
        for previous, current in zip(prices, prices[1:])
    ]

print(simple_returns([100, 110, 99]))
# approximately [0.1, -0.1]
```

فهرست خروجی یک مقدار کمتر از فهرست قیمت دارد، چون بازده به یک جفت قیمت نیاز دارد. اعداد نمونه فقط برای یادگیری فرمول هستند.

## آزمون‌های کوچک

```python
import unittest

class SimpleReturnsTests(unittest.TestCase):
    def test_calculates_consecutive_returns(self):
        result = simple_returns([100, 110, 99])
        self.assertAlmostEqual(result[0], 0.1)
        self.assertAlmostEqual(result[1], -0.1)

    def test_rejects_non_positive_price(self):
        with self.assertRaises(ValueError):
            simple_returns([100, 0])
```

در برنامهٔ واقعی، مقایسهٔ عددهای اعشاری معمولاً با تلورانس انجام می‌شود (`assertAlmostEqual`)؛ نمایش اعشاری همیشه دقیق نیست.

## تمرین

1. تابع را طوری تغییر بده که فهرست خالی یا یک‌قیمتی را رد کند.
2. ورودی‌هایی شامل رشته، صفر و `float("nan")` را آزمایش کن.
3. یک تست برای قیمت‌های `[50, 55]` بنویس. انتظار: بازده `0.1`.

### پاسخ و بررسی

- شرط `len(prices) < 2` هر دو حالت خالی و یک‌قیمتی را می‌گیرد.
- حلقهٔ اعتبارسنجی رشته، صفر و مقدار غیرمتناهی را رد می‌کند.
- از آنجا که محاسبهٔ اعشاری است، برای تست سوم از `assertAlmostEqual(result[0], 0.1)` استفاده کن.

## نکتهٔ طراحی

هر تابع را تا حد امکان به یک مسئولیت محدود کن. مثلاً اعتبارسنجی، محاسبه و چاپ گزارش را در سه گام جدا نگه دار؛ این کار عیب‌یابی و آزمون را آسان‌تر می‌کند.

## تمرین اجرایی

`simple_returns` و `cumulative_return` را با اعتبارسنجی کامل بنویس.

- فایل تمرین: `exercises/week02_returns.py`
- اجرای تست از پوشهٔ `quant-developer/code`: `python3 -m unittest tests.test_week02_returns -v`
- راهنمای کامل: [پوشهٔ کد](../../code/README.md)
