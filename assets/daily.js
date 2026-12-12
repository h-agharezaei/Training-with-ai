/*
 * Daily routine: one checklist per day, saved in this browser (localStorage).
 * Study days are Saturday to Wednesday; Thursday and Friday are rest or
 * catch-up days. Each study day has two ticks: the short daily English habit
 * and that weekday's main task. Links point at the current week, which is the
 * first week card not yet completed (state from assets/progress.js), so load
 * this script after progress.js.
 *
 * Storage: { "YYYY-MM-DD": { english: timestamp, main: timestamp } }
 */
(function () {
  "use strict";

  const STORAGE_KEY = "training-with-ai:daily:v1";
  const root = document.getElementById("daily-app");
  if (!root) return;

  const PERSIAN = "۰۱۲۳۴۵۶۷۸۹";
  const fa = (n) => String(n).replace(/\d/g, (d) => PERSIAN[d]);
  const dayName = new Intl.DateTimeFormat("fa-IR", { weekday: "long" });
  const shortDay = new Intl.DateTimeFormat("fa-IR", { weekday: "short" });
  const dayNum = new Intl.DateTimeFormat("fa-IR", { day: "numeric" });
  const LETTER = ["ی", "د", "س", "چ", "پ", "ج", "ش"]; // by Date.getDay(), for narrow screens
  const fullDate = new Intl.DateTimeFormat("fa-IR", { weekday: "long", day: "numeric", month: "long" });

  function load() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY)) || {}; } catch { return {}; }
  }
  function save() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); return true; } catch { return false; }
  }

  // Local calendar dates only; toISOString() would shift days near midnight.
  const keyOf = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const addDays = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
  const startOfToday = () => { const n = new Date(); return new Date(n.getFullYear(), n.getMonth(), n.getDate()); };
  const isStudyDay = (d) => d.getDay() !== 4 && d.getDay() !== 5; // Thu, Fri off

  // Current week = first week card not yet fully ticked.
  function currentWeek() {
    const cards = [...document.querySelectorAll(".week-card")];
    const index = Math.max(0, cards.findIndex((c) => !c.classList.contains("is-done")));
    const card = cards[index];
    if (!card) return { label: "", english: null, quant: null, anchor: null };
    if (!card.id) card.id = `week-${String(index + 1).padStart(2, "0")}`;
    const link = (part) => card.querySelector(`a[href*="${part}"]`);
    return {
      label: card.querySelector(".week-index")?.textContent.trim() || "",
      english: link("english/"),
      quant: link("quant-developer/lessons/"),
      anchor: `#${card.id}`,
    };
  }

  const ENGLISH_HABIT = {
    id: "english",
    title: "انگلیسی روزانه (۱۰ تا ۱۵ دقیقه)",
    detail: "۵ عبارت از درس انگلیسی هفته را با 🔊 گوش کن، با 🐢 آهسته تکرار کن و یکی را در جمله‌ای دربارهٔ کار خودت به کار ببر.",
    link: (w) => w.english,
  };

  // Keyed by Date.getDay(): 6 = Saturday ... 3 = Wednesday.
  const MAIN_TASKS = {
    6: { title: "درس انگلیسی هفته", detail: "واژه‌ها، عبارت‌ها، اشتباه‌های رایج و دو گفت‌وگو.", output: "گفت‌وگوها را یک بار با صدای بلند خوانده‌ای.", link: (w) => w.english },
    0: { title: "درس فنی هفته", detail: "فقط خواندن و فهمیدن مفهوم؛ هنوز سراغ کد نرو.", output: "خلاصهٔ درس در ۳ خط، بدون نگاه به درس.", link: (w) => w.quant },
    1: { title: "تمرین کد", detail: "فایل exercises همان هفته را کامل کن. راه‌حل فقط بعد از ۲۰ دقیقه گیر کردن.", output: "تست‌های هفته سبز شده‌اند.", href: "./quant-developer/code/index.html" },
    2: { title: "تمرین‌های درس انگلیسی", detail: "۶ تمرین درس، به‌خصوص «بازنویسی» و «تولید متن».", output: "۳ جملهٔ انگلیسی دربارهٔ کار فنی همین هفته.", link: (w) => w.english },
    3: { title: "مرور ترکیبی", detail: "کار این هفته را ۲ دقیقه به انگلیسی توضیح بده؛ با صدای بلند یا ضبط کن.", output: "کارهای هفته را در کارت هفتهٔ پایین تیک زده‌ای.", link: (w) => w.anchor },
  };

  function tasksFor(date) {
    if (!isStudyDay(date)) return [];
    return [ENGLISH_HABIT, { id: "main", ...MAIN_TASKS[date.getDay()] }];
  }
  function doneCount(date) {
    const day = state[keyOf(date)] || {};
    return tasksFor(date).filter((t) => day[t.id]).length;
  }
  const isComplete = (date) => isStudyDay(date) && doneCount(date) === tasksFor(date).length;

  // Consecutive complete study days, ending today (or yesterday if today is still open).
  function streak(today) {
    let count = 0;
    for (let d = today, i = 0; i < 1000; d = addDays(d, -1), i += 1) {
      if (!isStudyDay(d)) continue;
      if (isComplete(d)) count += 1;
      else if (keyOf(d) !== keyOf(today)) break;
    }
    return count;
  }

  const state = load();
  const storageWorks = save();
  let today = startOfToday();
  let selected = today;

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function renderStrip() {
    const strip = el("div", "daily-strip");
    strip.setAttribute("role", "group");
    strip.setAttribute("aria-label", "روزهای این هفته");
    const offset = (today.getDay() + 1) % 7; // days since Saturday
    for (let i = 0; i < 7; i += 1) {
      const d = addDays(today, i - offset);
      const chip = el("button", "daily-chip");
      chip.type = "button";
      const future = d > today;
      const done = doneCount(d);
      const total = tasksFor(d).length;
      let status = "استراحت";
      if (total) status = future ? "هنوز نرسیده" : `${fa(done)} از ${fa(total)}`;
      chip.append(
        el("span", "daily-chip-day", shortDay.format(d)),
        el("span", "daily-chip-letter", LETTER[d.getDay()]),
        el("span", "daily-chip-num", dayNum.format(d)));
      chip.append(el("span", "daily-chip-mark", !total ? "–" : done === total ? "✓" : done ? "◐" : "○"));
      chip.classList.toggle("is-rest", !total);
      chip.classList.toggle("is-full", total > 0 && done === total);
      chip.classList.toggle("is-partial", done > 0 && done < total);
      chip.classList.toggle("is-today", keyOf(d) === keyOf(today));
      chip.setAttribute("aria-pressed", String(keyOf(d) === keyOf(selected)));
      chip.setAttribute("aria-label", `${fullDate.format(d)}: ${status}`);
      chip.disabled = future;
      chip.dataset.key = `chip-${keyOf(d)}`;
      chip.addEventListener("click", () => { selected = d; render(); });
      strip.append(chip);
    }
    return strip;
  }

  function renderTasks(week) {
    const wrap = el("div", "daily-day");
    const isToday = keyOf(selected) === keyOf(today);
    const heading = el("h3", "daily-day-title", isToday ? `امروز، ${fullDate.format(selected)}` : fullDate.format(selected));
    wrap.append(heading);
    if (!isToday) {
      const back = el("button", "daily-back", "برگشت به امروز");
      back.type = "button";
      back.dataset.key = "back";
      back.addEventListener("click", () => { selected = today; render(); });
      heading.append(back);
    }

    const tasks = tasksFor(selected);
    if (!tasks.length) {
      const offset = (today.getDay() + 1) % 7;
      const open = [];
      for (let i = 0; i < offset; i += 1) {
        const d = addDays(today, i - offset);
        if (isStudyDay(d) && !isComplete(d)) open.push(dayName.format(d));
      }
      wrap.append(el("p", "daily-rest", open.length
        ? `روز استراحت یا جبرانی. این هفته ${open.join("، ")} کامل نشده؛ اگر وقت داری، روی آن روز در نوار بالا بزن و جبران کن.`
        : "روز استراحت. همهٔ روزهای این هفته کامل شده‌اند؛ آفرین!"));
      return wrap;
    }

    const day = state[keyOf(selected)] || {};
    const list = el("ul", "daily-tasks");
    tasks.forEach((task) => {
      const li = el("li", "task");
      const input = document.createElement("input");
      input.type = "checkbox";
      input.checked = Boolean(day[task.id]);
      input.dataset.key = `task-${task.id}`;
      const text = el("span", "task-text");
      text.append(el("strong", null, task.title), document.createTextNode(` — ${task.detail}`));
      if (task.output) text.append(el("span", "daily-output", `خروجی: ${task.output}`));
      const label = document.createElement("label");
      label.append(input, text);
      li.append(label);
      li.classList.toggle("is-checked", input.checked);

      const ref = task.href || (task.link && task.link(week));
      const target = typeof ref === "string" ? ref : ref?.getAttribute("href");
      if (target) {
        const a = el("a", "daily-link", week.label && !task.href ? `باز کردن (${week.label}) ←` : "باز کردن ←");
        a.href = target;
        li.append(a);
      }

      const dateKey = keyOf(selected);
      input.addEventListener("change", () => {
        const entry = state[dateKey] || {};
        if (input.checked) entry[task.id] = Date.now(); else delete entry[task.id];
        if (Object.keys(entry).length) state[dateKey] = entry; else delete state[dateKey];
        save();
        render();
      });
      list.append(li);
    });
    wrap.append(list);
    return wrap;
  }

  function renderStats() {
    const stats = el("div", "progress-label daily-stats");
    const days = Object.keys(state).filter((k) => {
      const [y, m, d] = k.split("-").map(Number);
      return isComplete(new Date(y, m - 1, d));
    }).length;
    const s = streak(today);
    stats.append(el("span", null,
      `زنجیرهٔ روزهای کامل: ${fa(s)} روز · کل روزهای کامل: ${fa(days)}` +
      (storageWorks ? "" : " — این مرورگر اجازهٔ ذخیره نمی‌دهد.")));
    const reset = el("button", "progress-reset", "پاک‌کردن سابقهٔ روزانه");
    reset.type = "button";
    reset.dataset.key = "reset";
    reset.addEventListener("click", () => {
      if (!window.confirm("همهٔ تیک‌های برنامهٔ روزانه در این مرورگر پاک شود؟")) return;
      Object.keys(state).forEach((k) => delete state[k]);
      save();
      render();
    });
    stats.append(reset);
    return stats;
  }

  function render() {
    const week = currentWeek();
    const active = document.activeElement;
    const focusKey = active && root.contains(active) ? active.dataset.key : null;
    root.replaceChildren(renderStrip(), renderTasks(week), renderStats());
    // Keep keyboard focus on the matching control after re-rendering.
    if (focusKey) root.querySelector(`[data-key="${focusKey}"]`)?.focus();
  }

  // Week ticks change the current week; a page left open past midnight moves to the new day.
  document.addEventListener("change", (e) => { if (e.target.closest(".week-card")) render(); });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) return;
    const now = startOfToday();
    if (keyOf(now) !== keyOf(today)) { today = now; selected = now; render(); }
  });
  render();
})();
