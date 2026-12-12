# کد اجرایی مسیر Quant Developer

این پوشه تمرین‌های کدنویسی درس‌های ۲ تا ۱۰ را قابل‌اجرا می‌کند. فقط Python 3.10 یا جدیدتر لازم است و هیچ کتابخانهٔ بیرونی‌ای نصب نمی‌شود. تست‌ها با `unittest` خودِ Python اجرا می‌شوند و به اینترنت نیاز ندارند.

> همهٔ داده‌ها ساختگی‌اند. خروجی‌ها آموزشی‌اند و سیگنال یا توصیهٔ معاملاتی نیستند.

## ساختار

```text
code/
├── data/          دادهٔ نمونه: یک فایل سالم و یک فایل با خطاهای عمدی
├── exercises/     کد تو — تابع‌ها خالی‌اند و باید کاملشان کنی
├── solutions/     پاسخ مرجع — اول خودت تلاش کن، بعد مقایسه کن
└── tests/         تست‌های هر هفته؛ هم روی exercises و هم روی solutions اجرا می‌شوند
```

## اجرا

همهٔ دستورها را از داخل همین پوشه (`quant-developer/code`) اجرا کن.

```bash
# تست‌های یک هفته روی کد خودت (در ابتدا شکست می‌خورند — طبیعی است)
python3 -m unittest tests.test_week02_returns -v

# همهٔ تست‌ها روی کد خودت
python3 -m unittest

# همهٔ تست‌ها روی پاسخ مرجع (باید سبز باشند)
QUANT_TARGET=solutions python3 -m unittest
```

هدف هر هفته این است که تست‌های همان هفته روی `exercises/` سبز شوند. پیام `NotImplementedError: week N: ...` یعنی هنوز آن تابع را ننوشته‌ای.

## برنامهٔ هفتگی

| هفته | درس | فایل تمرین | تست |
|---|---|---|---|
| ۲ | [پایه‌های Python](../lessons/02-python-basics/index.html) | `exercises/week02_returns.py` | `tests.test_week02_returns` |
| ۳ | [دادهٔ بازار](../lessons/03-market-data/index.html) | `exercises/week03_market_data.py` | `tests.test_week03_market_data` |
| ۴ | [آمار و بازده](../lessons/04-statistics-and-returns/index.html) | `exercises/week04_statistics.py` | `tests.test_week04_statistics` |
| ۵ | [بک‌تست](../lessons/05-backtesting/index.html) | `exercises/week05_backtest.py` | `tests.test_week05_backtest` |
| ۶ | [ریسک](../lessons/06-risk-and-evaluation/index.html) | `exercises/week06_risk.py` | `tests.test_week06_risk` |
| ۷ | [طراحی سیستم](../lessons/07-system-design/index.html) | تمرین کتبی؛ ساختار pipeline هفتهٔ ۱۰ را از پیش طراحی کن | — |
| ۸ | [آزمون‌پذیری](../lessons/08-testing-and-operations/index.html) | `tests/test_week08_your_tests.py` — این بار خودِ تست را می‌نویسی | `tests.test_week08_your_tests` |
| ۹ | [کارایی](../lessons/09-performance/index.html) | `exercises/week09_performance.py` | `tests.test_week09_performance` |
| ۱۰ | [پروژهٔ پایانی](../lessons/10-capstone/index.html) | `exercises/week10_pipeline.py` | `tests.test_week10_pipeline` |

هفته‌های ۴ و ۵ از تابع‌های هفتهٔ ۲ استفاده می‌کنند و هفتهٔ ۱۰ از همهٔ هفته‌ها. پس به‌ترتیب جلو برو.

## دستورهای اضافه

```bash
# مقایسهٔ سرعت نسخهٔ ساده و سریع میانگین متحرک (هفتهٔ ۹)
python3 -m exercises.week09_performance

# اجرای pipeline پایانی روی دادهٔ سالم و دادهٔ خراب (هفتهٔ ۱۰)
python3 -m exercises.week10_pipeline data/prices_clean.csv
python3 -m exercises.week10_pipeline data/prices_dirty.csv
```

اجرای دوم باید با خطا تمام شود و همهٔ مشکل‌های داده را با شمارهٔ ردیف نشان دهد. pipeline هیچ ردیفی را بی‌صدا حذف نمی‌کند.

## روش کار پیشنهادی

1. درس هفته را بخوان.
2. تست‌های همان هفته را باز کن و بخوان؛ تست‌ها دقیق‌ترین تعریف رفتار مورد انتظارند.
3. تابع‌ها را در `exercises/` بنویس تا تست‌ها سبز شوند.
4. بعد فایل هم‌نام در `solutions/` را با کد خودت مقایسه کن و تفاوت‌ها را یادداشت کن.
