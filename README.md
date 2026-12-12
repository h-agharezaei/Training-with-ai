# فضای آموزش و یادگیری

این فضای کاری دو مسیر مستقل دارد: تمرین انگلیسیِ محیط کار و یادگیری فنی Quant Development. هر مسیر پوشه و درس‌های خودش را دارد تا آموزش زبان با آموزش تخصصی قاطی نشود.

برای دنبال‌کردن هر دو مسیر به‌ترتیب، از [صفحهٔ برنامهٔ مطالعاتی ۱۰ هفته‌ای](./study-plan.html) یا [نسخهٔ Markdown برنامه](./study-plan.md) استفاده کن.

اصطلاح‌های مشترک دو مسیر را در [واژه‌نامه](./glossary.html) پیدا کن؛ معنی فارسی، تعریف، جملهٔ نمونه با تلفظ و لینک درس‌های مرتبط.

## مسیرها

### ۱. انگلیسی کاری

- [فهرست ۱۱ درس انگلیسی کاری](./english/README.md) — از مکالمهٔ روزمره تا گزارش فنی و ارائهٔ پروژه.
- [درس ۱: انگلیسی محاوره‌ای در محیط کار](./english/01-workplace-english/index.html)
- [درس ۲: انگلیسی کاری برای Quant Developer](./english/02-quant-developer/index.html)

### ۲. یادگیری Quant Developer

- [نقشهٔ راه و فهرست درس‌ها](./quant-developer/README.md) — برنامهٔ مرحله‌ای برای یادگیری نقش و مهارت‌های فنی Quant Developer.
- [درس ۱: نقش و نقشهٔ سیستم](./quant-developer/lessons/01-role-and-workflow/index.html) — شروع مسیر فنی با شناخت مسئولیت‌ها و جریان کلی کار.

## ساختار پوشه‌ها

```text
Training with AI/
├── README.md
├── study-plan.md
├── glossary.html
├── assets/            طراحی مشترک و فونت (راهنما: assets/README.md)
├── english/
│   ├── README.md
│   ├── assets/
│   ├── 01-workplace-english/
│   ├── 02-quant-developer/
│   └── 03 ... 11/
└── quant-developer/
    ├── README.md
    └── lessons/
        └── 01 ... 10/
```

آموزش انگلیسی برای تمرین زبان است؛ مسیر Quant Developer مفاهیم و مهارت‌های فنی همان شغل را آموزش می‌دهد. هر دو مسیر ۱۰ هفته را پوشش می‌دهند و فایل [برنامهٔ مطالعاتی](./study-plan.md) درس هر هفته و تمرین‌های متناظر را پیوند می‌دهد.

## ساخت و انتشار

سایت فقط از فایل‌های ثابت ساخته شده و روی سیستم خودت (با باز کردن `index.html`) و روی GitHub Pages یکسان کار می‌کند. صفحهٔ اصلی سایت `index.html` است.

چند صفحه از روی فایل‌های Markdown ساخته می‌شوند: فهرست درس‌های انگلیسی، نقشهٔ راه فنی، راهنمای کد، راهنمای داده و درس‌های فنی ۲ تا ۱۰. بعد از ویرایش هر کدام از این READMEها، از ریشهٔ پروژه اجرا کن:

```bash
python3 tools/build_site.py          # ساختن دوبارهٔ صفحه‌ها
python3 tools/build_site.py --check  # فقط بررسی به‌روز بودن
python3 tools/check_links.py         # بررسی لینک‌ها، شامل حروف بزرگ و کوچک و لینک به فایل Markdown
node english/tools/check-lessons.mjs # بررسی دادهٔ درس‌های انگلیسی
```

فایل `.nojekyll` به GitHub Pages می‌گوید فایل‌ها را بدون پردازش Jekyll منتشر کند.
