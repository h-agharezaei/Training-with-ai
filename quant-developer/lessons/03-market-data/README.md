# درس ۳: دادهٔ بازار و سری زمانی

## هدف‌ها

- تعریف قرارداد روشن برای هر ردیف داده
- تشخیص زمان نامرتب یا تکراری، مقدار غیرمعتبر و منطقهٔ زمانی نامشخص
- فهمیدن اینکه پرکردن خودکار فاصله‌ها می‌تواند اطلاعات تازه‌ای بسازد

## قرارداد داده

برای یک ردیف کندل نمونه، قرارداد می‌تواند شامل این موارد باشد:

- `timestamp`: زمان شروع یا پایان بازه؛ قرارداد باید یکی را مشخص کند.
- `open`, `high`, `low`, `close`: عددهای متناهی و مثبت.
- `volume`: عدد متناهی و نامنفی.
- منطقهٔ زمانی: ترجیحاً مشخص و نرمال‌شده به UTC.

قواعد سازگاری کندل: `low <= open <= high`، `low <= close <= high` و `low <= high`. دادهٔ خام را قبل از تغییر حفظ کن تا تبدیل‌ها قابل ردیابی باشند.

## زمان و ترتیب

- timestamp تکراری را بی‌صدا حذف نکن؛ ابتدا منبع و سیاست حل تعارض را مشخص کن.
- فاصلهٔ زمانی می‌تواند تعطیلی بازار یا دادهٔ ازدست‌رفته باشد؛ علت را از روی فاصله به‌تنهایی حدس نزن.
- forward-fill قیمت ممکن است برای بعضی تحلیل‌ها مجاز و برای بعضی دیگر گمراه‌کننده باشد. سیاست باید وابسته به مسئله و مستند باشد.
- برای سهام، رویدادهایی مانند تقسیم سهم می‌توانند مقایسهٔ قیمت خام را مخدوش کنند؛ تعدیل داده باید منبع و روش مشخص داشته باشد.

## مثال: بررسی ردیف‌های مرتب

این مثال ورودی‌ای را فرض می‌کند که هر عضو آن dict است و timestamp آن از نوع `datetime` قابل‌مقایسه است:

```python
from datetime import datetime
import math

def validate_rows(rows):
    previous_timestamp = None

    for row in rows:
        timestamp = row.get("timestamp")
        close = row.get("close")

        if not isinstance(timestamp, datetime):
            raise ValueError("Timestamp must be a datetime")
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise ValueError("Timestamp must include a timezone")
        if not isinstance(close, (int, float)):
            raise ValueError("Close must be numeric")
        if not math.isfinite(close) or close <= 0:
            raise ValueError("Close must be finite and positive")
        if previous_timestamp is not None and timestamp <= previous_timestamp:
            raise ValueError("Timestamps must be strictly increasing")

        previous_timestamp = timestamp
```

این تابع ترتیب را بررسی می‌کند؛ تبدیل منطقهٔ زمانی به UTC باید سیاست جداگانه و روشن داشته باشد.

## تمرین

1. چه تفاوتی بین «دادهٔ گمشده» و «قیمت بدون تغییر» وجود دارد؟
2. دو timestamp یکسان دریافت کردی. چه اطلاعاتی لازم است تا تصمیم بگیری کدام رکورد را نگه داری؟
3. شرط بررسی `volume >= 0` را به اعتبارسنج اضافه کن.

### پاسخ و بررسی

- قیمت بدون تغییر یک مشاهدهٔ معتبر است؛ مقدار گمشده یعنی مشاهده در دسترس نیست. این دو را یکی فرض نکن.
- منبع، زمان دریافت، تعریف رکورد و قاعدهٔ تقدم باید روشن شود؛ حذف تصادفی می‌تواند داده را تغییر دهد.
- ابتدا `volume` را عدد متناهی بررسی کن، سپس منفی‌نبودنش را کنترل کن.

## خروجی مورد انتظار

یک قرارداد دادهٔ یک‌صفحه‌ای بنویس: نام فیلدها، نوع و واحد، تعریف timestamp، منطقهٔ زمانی، قواعد اعتبار و سیاست برخورد با نقص‌ها.

## تمرین اجرایی

اعتبارسنجی را بنویس که همهٔ مشکل‌های `data/prices_dirty.csv` را با شمارهٔ ردیف گزارش کند، از جمله حجم منفی، زمان تکراری و ترتیب نامعتبر.

- فایل تمرین: `exercises/week03_market_data.py`
- اجرای تست از پوشهٔ `quant-developer/code`: `python3 -m unittest tests.test_week03_market_data -v`
- راهنمای کامل: [پوشهٔ کد](../../code/README.md)
