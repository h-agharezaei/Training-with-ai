# قالب درس‌های انگلیسی (درس ۳ به بعد)

هر درس یک فایل `index.html` است که فقط محتوا را به شکل داده نگه می‌دارد. نمایش، فیلترها و تمرین‌های تعاملی را `lesson.js` می‌سازد و ظاهر از `lessons.css` و `../../assets/site.css` می‌آید. برای درس تازه، [درس ۳](../03-clarifying-requirements/index.html) را کپی کن و فقط بخش `window.LESSON` و متن‌های بالای صفحه را عوض کن.

## ساختار داده

```js
window.LESSON = {
  number: 3,                       // باید با شمارهٔ پوشه یکی باشد
  vocabulary: [{ en, fa }],        // حدود ۷ واژه
  phrases: [{                      // ۱۲ تا ۱۵ عبارت
    category,                      // دستهٔ فارسی
    register,                      // "casual" | "formal" | "written" — هر سه باید باشند
    english, pronunciation, translation, usage
  }],
  mistakes: [{ wrong, right, note }],        // ۳ تا ۵ اشتباه رایج فارسی‌زبان‌ها
  dialogues: [                               // دقیقاً دو گفت‌وگو
    { title, kind: "meeting", lines: [{ speaker, english, persian }] },
    { title, kind: "message", lines: [...] }
  ],
  exercises: {
    quiz: [1, 4, 8, 11, 13],                 // ۵ شمارهٔ عبارت (از صفر)؛ گزینه‌های غلط خودکار ساخته می‌شوند
    fillBlanks: [{ sentence: "... ___ ...", options: [...], answer, note }],
    rewrite: [{ prompt, source, model }],    // محاوره‌ای/تند → حرفه‌ای
    translate: [{ persian, model }],         // فارسی → انگلیسی
    speaking: "تکلیف شفاهی",
    production: { task, link, linkLabel, model }  // وصل به درس فنی همان هفته
  }
};
```

متن‌ها با `textContent` درج می‌شوند، پس به escape کردن HTML نیازی نیست.

## بررسی پیش از commit

از ریشهٔ پروژه اجرا کن:

```bash
node english/tools/check-lessons.mjs
```

این اسکریپت تعداد عبارت‌ها، وجود هر سه سطح، شمارهٔ عبارت‌های آزمون، وجود جواب در گزینه‌ها، لینک‌ها و کامل بودن هر بخش را بررسی می‌کند.
