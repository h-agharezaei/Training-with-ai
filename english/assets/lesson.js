/*
 * Shared renderer for English lessons 3+.
 * Each lesson page defines `window.LESSON` (see english/assets/LESSON_FORMAT.md)
 * and includes this script after it. All text is inserted with textContent,
 * so lesson data never needs HTML escaping.
 */
(function () {
  "use strict";

  const REGISTERS = {
    casual: "محاوره‌ای",
    formal: "رسمی / جلسه",
    written: "نوشتاری / ایمیل و Slack",
  };

  const data = window.LESSON;
  if (!data) return;

  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs || {})) {
      if (value === undefined || value === null || value === false) continue;
      if (key === "class") node.className = value;
      else if (key === "text") node.textContent = value;
      else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
      else node.setAttribute(key, value === true ? "" : value);
    }
    for (const child of children.flat(Infinity)) {
      if (child === null || child === undefined || child === false) continue;
      node.append(child instanceof Node ? child : document.createTextNode(String(child)));
    }
    return node;
  }

  const en = (text, tag = "p", cls = "en") => el(tag, { class: cls, lang: "en", dir: "ltr", text });
  // 🔊/🐢 buttons from ../../assets/speech.js (absent if the browser cannot speak English)
  const say = (text) => (window.Speech && window.Speech.supported ? window.Speech.buttons(text) : null);

  function sectionHeading(title, hint) {
    return el("div", { class: "section-heading" }, el("h2", { text: title }), hint ? el("p", { text: hint }) : null);
  }

  // Deterministic shuffle so the page looks the same on every load.
  function shuffle(items, seed) {
    const result = items.slice();
    let state = seed + 1;
    for (let i = result.length - 1; i > 0; i -= 1) {
      state = (state * 9301 + 49297) % 233280;
      const j = Math.floor((state / 233280) * (i + 1));
      [result[i], result[j]] = [result[j], result[i]];
    }
    return result;
  }

  // ---------- phrases ----------
  function renderPhrases(root) {
    const filter = el("select", { id: "register-filter" },
      el("option", { value: "all", text: "همهٔ سطح‌ها" }),
      Object.entries(REGISTERS).map(([value, label]) => el("option", { value, text: label })));
    const toggle = el("button", { class: "secondary-button", type: "button", text: "نمایش همهٔ ترجمه‌ها" });
    const count = el("span", { class: "count", "aria-live": "polite" });
    const grid = el("div", { class: "phrase-grid" });

    const cards = data.phrases.map((phrase, index) => {
      const details = el("div", { class: "phrase-details", hidden: true },
        el("p", { class: "translation" }, el("strong", { text: "معنی: " }), phrase.translation),
        el("p", { class: "usage", text: phrase.usage }));
      const reveal = el("button", { class: "reveal-button", type: "button", "aria-expanded": "false", text: "نمایش معنی و کاربرد" });
      reveal.addEventListener("click", () => setOpen(card, details.hidden));
      const card = el("article", { class: "phrase-card", "data-register": phrase.register },
        el("div", { class: "card-top" },
          el("span", { class: `register register-${phrase.register}`, text: REGISTERS[phrase.register] }),
          el("span", { class: "number", text: String(index + 1).padStart(2, "0") })),
        el("span", { class: "category", text: phrase.category }),
        en(phrase.english, "p", "en english"),
        el("div", { class: "say-row" }, say(phrase.english), el("p", { class: "pronunciation", text: phrase.pronunciation })),
        details,
        el("div", { class: "card-actions" }, reveal));
      return card;
    });

    function setOpen(card, open) {
      card.querySelector(".phrase-details").hidden = !open;
      const button = card.querySelector(".reveal-button");
      button.setAttribute("aria-expanded", String(open));
      button.textContent = open ? "پنهان‌کردن معنی" : "نمایش معنی و کاربرد";
      syncToggle();
    }

    function visibleCards() { return cards.filter((card) => !card.hidden); }

    function syncToggle() {
      const shown = visibleCards();
      const allOpen = shown.length > 0 && shown.every((card) => !card.querySelector(".phrase-details").hidden);
      toggle.textContent = allOpen ? "پنهان‌کردن همهٔ ترجمه‌ها" : "نمایش همهٔ ترجمه‌ها";
      toggle.dataset.open = String(allOpen);
    }

    function applyFilter() {
      cards.forEach((card) => { card.hidden = filter.value !== "all" && card.dataset.register !== filter.value; });
      count.textContent = `${visibleCards().length} عبارت`;
      syncToggle();
    }

    filter.addEventListener("change", applyFilter);
    toggle.addEventListener("click", () => {
      const open = toggle.dataset.open !== "true";
      visibleCards().forEach((card) => setOpen(card, open));
    });

    grid.append(...cards);
    root.append(
      sectionHeading("عبارت‌های کلیدی", "هر عبارت را بلند بخوان، بعد معنی‌اش را ببین. سطح رسمی‌بودن را از برچسب بالای کارت بفهم."),
      el("div", { class: "toolbar" }, el("label", { for: "register-filter", text: "سطح:" }), filter, toggle, count),
      grid);
    applyFilter();
  }

  // ---------- vocabulary ----------
  function renderVocabulary(root) {
    if (!data.vocabulary || !data.vocabulary.length) return;
    root.append(
      sectionHeading("واژگان این درس"),
      el("div", { class: "term-list" }, data.vocabulary.map((term) =>
        el("span", { class: "term" }, el("span", { lang: "en", dir: "ltr", text: term.en }), " · ", term.fa))));
  }

  // ---------- common mistakes ----------
  function renderMistakes(root) {
    root.append(
      sectionHeading("اشتباه‌های رایج فارسی‌زبان‌ها", "این‌ها از ترجمهٔ کلمه‌به‌کلمه از فارسی می‌آیند."),
      el("div", { class: "mistake-list" }, data.mistakes.map((item) =>
        el("article", { class: "mistake" },
          el("p", { class: "wrong" }, el("span", { class: "mark", "aria-label": "نادرست", text: "✗" }), en(item.wrong, "span")),
          el("p", { class: "right" }, say(item.right), el("span", { class: "mark", "aria-label": "درست", text: "✓" }), en(item.right, "span")),
          el("p", { class: "note", text: item.note })))));
  }

  // ---------- dialogues ----------
  function renderDialogues(root) {
    root.append(sectionHeading("گفت‌وگوهای نمونه", "اول متن انگلیسی را بخوان و معنی را حدس بزن، بعد ترجمه را باز کن."));
    data.dialogues.forEach((dialogue) => {
      const lines = dialogue.lines.map((line) => el("div", { class: "dialogue-line" },
        el("span", { class: "speaker", lang: "en", dir: "ltr", text: line.speaker }),
        el("div", { class: "line-row" }, en(line.english, "span"), say(line.english)),
        el("p", { class: "dialogue-fa", hidden: true, text: line.persian })));
      const toggle = el("button", { class: "reveal-button", type: "button", text: "نمایش ترجمه" });
      toggle.addEventListener("click", () => {
        const hidden = !lines[0].querySelector(".dialogue-fa").hidden;
        lines.forEach((line) => { line.querySelector(".dialogue-fa").hidden = hidden; });
        toggle.textContent = hidden ? "نمایش ترجمه" : "پنهان‌کردن ترجمه";
      });
      root.append(el("section", { class: `dialogue dialogue-${dialogue.kind}` },
        el("div", { class: "dialogue-head" },
          el("h3", { text: dialogue.title }),
          el("span", { class: "dialogue-kind", text: dialogue.kind === "message" ? "پیام نوشتاری" : "گفت‌وگوی جلسه" })),
        lines,
        toggle));
    });
  }

  // ---------- exercises ----------
  function exerciseBox(number, title, hint, ...body) {
    return el("section", { class: "exercise" },
      el("div", { class: "exercise-head" },
        el("span", { class: "exercise-number", text: `تمرین ${number}` }),
        el("h3", { text: title })),
      hint ? el("p", { class: "exercise-hint", text: hint }) : null,
      body);
  }

  function choiceGroup(options, correct, onDone, renderLabel) {
    const feedback = el("p", { class: "feedback", "aria-live": "polite" });
    const buttons = options.map((option) => el("button", { class: "choice", type: "button" }, renderLabel(option)));
    buttons.forEach((button, index) => button.addEventListener("click", () => {
      buttons.forEach((b) => { b.disabled = true; });
      const ok = options[index] === correct;
      button.classList.add(ok ? "correct" : "incorrect");
      if (!ok) buttons[options.indexOf(correct)].classList.add("correct");
      feedback.textContent = onDone(ok);
    }));
    return [el("div", { class: "choices" }, buttons), feedback];
  }

  function renderQuiz() {
    const list = el("ol", { class: "item-list" });
    data.exercises.quiz.forEach((phraseIndex, n) => {
      const answer = data.phrases[phraseIndex];
      const others = shuffle(data.phrases.map((_, i) => i).filter((i) => i !== phraseIndex), n * 7 + phraseIndex).slice(0, 3);
      const options = shuffle([phraseIndex, ...others], n + 3);
      list.append(el("li", {},
        el("p", { class: "question" }, en(answer.english, "span", "en english"), say(answer.english)),
        ...choiceGroup(options, phraseIndex,
          (ok) => (ok ? "درسته! " : `پاسخ درست: ${answer.translation} — `) + answer.usage,
          (i) => data.phrases[i].translation)));
    });
    return exerciseBox(1, "معنی را انتخاب کن", "کدام ترجمه با عبارت انگلیسی جور است؟", list);
  }

  function renderFillBlanks() {
    const list = el("ol", { class: "item-list" });
    data.exercises.fillBlanks.forEach((item) => {
      const [before, after] = item.sentence.split("___");
      const blank = el("span", { class: "blank", text: "_____" });
      const [choices, feedback] = choiceGroup(item.options, item.answer, (ok) => {
        blank.textContent = item.answer;
        blank.classList.add("filled");
        return (ok ? "درسته! " : `پاسخ درست: ${item.answer} — `) + item.note;
      }, (option) => en(option, "span"));
      list.append(el("li", {},
        el("p", { class: "question en", lang: "en", dir: "ltr" }, before, blank, after),
        choices, feedback));
    });
    return exerciseBox(2, "جای خالی را پر کن", "کلمهٔ درست را انتخاب کن؛ بیشتر این‌ها حرف اضافه یا فعل‌هایی‌اند که فارسی‌زبان‌ها اشتباه می‌گیرند.", list);
  }

  function writeAndCompare(prompt, source, model, label) {
    const input = el("textarea", { rows: "2", dir: "ltr", lang: "en", placeholder: "Write your answer here…", "aria-label": label });
    const answer = el("div", { class: "model-answer", hidden: true },
      el("strong", { text: "یک پاسخ خوب: " }), say(model), en(model, "span"));
    const button = el("button", { class: "secondary-button", type: "button", text: "مقایسه با پاسخ نمونه" });
    button.addEventListener("click", () => {
      answer.hidden = !answer.hidden;
      button.textContent = answer.hidden ? "مقایسه با پاسخ نمونه" : "پنهان‌کردن پاسخ";
    });
    return el("li", {},
      prompt ? el("p", { class: "prompt", text: prompt }) : null,
      source, input, el("div", { class: "row" }, button), answer);
  }

  function renderRewrite() {
    const list = el("ol", { class: "item-list" });
    data.exercises.rewrite.forEach((item) => list.append(
      writeAndCompare(item.prompt, en(item.source, "p", "en source"), item.model, "بازنویسی")));
    return exerciseBox(3, "رسمی‌تر بازنویسی کن", "جملهٔ محاوره‌ای را برای جلسه یا ایمیل کاری بازنویسی کن. پاسخ نمونه فقط یکی از چند پاسخ درست است.", list);
  }

  function renderTranslate() {
    const list = el("ol", { class: "item-list" });
    data.exercises.translate.forEach((item) => list.append(
      writeAndCompare(null, el("p", { class: "source-fa", text: item.persian }), item.model, "ترجمه")));
    return exerciseBox(4, "به انگلیسی بگو", "اول بلند بگو، بعد بنویس، بعد با پاسخ نمونه مقایسه کن.", list);
  }

  function renderSpeaking() {
    return exerciseBox(5, "تمرین شفاهی", null,
      el("p", { text: data.exercises.speaking }),
      el("p", { class: "exercise-hint", text: "صدایت را ضبط کن و یک بار گوش بده: کجا مکث کردی؟ کدام کلمه را مطمئن نبودی؟" }));
  }

  function renderProduction() {
    const task = data.exercises.production;
    const list = el("ol", { class: "item-list" });
    list.append(writeAndCompare(null, null, task.model, "تمرین تولیدی"));
    return exerciseBox(6, "به کار فنی همین هفته وصلش کن", null,
      el("p", { text: task.task }),
      el("p", {}, el("a", { href: task.link, text: task.linkLabel })),
      list);
  }

  function renderExercises(root) {
    root.append(
      sectionHeading("تمرین", "به‌ترتیب جلو برو: از شناختن، به ساختن، به گفتن."),
      renderQuiz(), renderFillBlanks(), renderRewrite(), renderTranslate(), renderSpeaking(), renderProduction());
  }

  const mount = (id, render) => { const node = document.getElementById(id); if (node) render(node); };
  mount("vocabulary", renderVocabulary);
  mount("phrases", renderPhrases);
  mount("mistakes", renderMistakes);
  mount("dialogues", renderDialogues);
  mount("exercises", renderExercises);
})();
