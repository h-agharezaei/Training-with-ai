/*
 * Study-plan progress: turns each task in a .week-card into a checkbox and
 * remembers it in this browser (localStorage). Nothing leaves the device.
 * Tasks are keyed by week number + task text, so reordering tasks keeps
 * their state; editing a task's wording resets only that task.
 */
(function () {
  "use strict";

  const STORAGE_KEY = "training-with-ai:study-plan:v1";
  const PERSIAN = "۰۱۲۳۴۵۶۷۸۹";
  const fa = (n) => String(n).replace(/\d/g, (d) => PERSIAN[d]);

  function load() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY)) || {}; } catch { return {}; }
  }
  function save(state) {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); return true; } catch { return false; }
  }

  // Small stable hash so keys stay short.
  function hash(text) {
    let h = 5381;
    for (let i = 0; i < text.length; i += 1) h = ((h << 5) + h + text.charCodeAt(i)) >>> 0;
    return h.toString(36);
  }

  const cards = [...document.querySelectorAll(".week-card")];
  if (!cards.length) return;
  const state = load();
  const allTasks = [];

  cards.forEach((card, weekIndex) => {
    const counter = document.createElement("span");
    counter.className = "week-progress";
    counter.setAttribute("aria-live", "polite");
    card.querySelector(".week-heading").append(counter);

    const tasks = [...card.querySelectorAll(":scope > ul > li")].map((li) => {
      const key = `w${weekIndex + 1}-${hash(li.textContent.trim())}`;
      const input = document.createElement("input");
      input.type = "checkbox";
      input.checked = Boolean(state[key]);
      const text = document.createElement("span");
      text.className = "task-text";
      text.append(...li.childNodes);
      const label = document.createElement("label");
      label.append(input, text);
      li.append(label);
      li.classList.add("task");
      // Clicking a link inside the label should open it, not toggle the box.
      text.querySelectorAll("a").forEach((a) => a.addEventListener("click", (e) => e.stopPropagation()));
      input.addEventListener("change", () => {
        if (input.checked) state[key] = Date.now(); else delete state[key];
        save(state);
        refresh();
      });
      return { li, input };
    });
    allTasks.push(...tasks);
    card._tasks = tasks;
    card._counter = counter;
  });

  // Overall progress, shown in the intro box.
  const intro = document.querySelector(".plan-intro") || document.querySelector("main");
  const box = document.createElement("div");
  box.className = "progress";
  const label = document.createElement("div");
  label.className = "progress-label";
  const summary = document.createElement("span");
  const reset = document.createElement("button");
  reset.type = "button";
  reset.className = "progress-reset";
  reset.textContent = "پاک‌کردن پیشرفت";
  reset.addEventListener("click", () => {
    if (!window.confirm("همهٔ تیک‌های برنامه در این مرورگر پاک شود؟")) return;
    Object.keys(state).forEach((key) => delete state[key]);
    save(state);
    allTasks.forEach((task) => { task.input.checked = false; });
    refresh();
  });
  label.append(summary, reset);
  const bar = document.createElement("div");
  bar.className = "progress-bar";
  bar.setAttribute("role", "progressbar");
  bar.setAttribute("aria-label", "پیشرفت کل برنامه");
  bar.setAttribute("aria-valuemin", "0");
  bar.setAttribute("aria-valuemax", "100");
  const fill = document.createElement("span");
  bar.append(fill);
  box.append(label, bar);
  intro.append(box);

  const storageWorks = save(state);

  function refresh() {
    cards.forEach((card) => {
      const done = card._tasks.filter((t) => t.input.checked).length;
      card._tasks.forEach((t) => t.li.classList.toggle("is-checked", t.input.checked));
      card._counter.textContent = `${fa(done)} از ${fa(card._tasks.length)}`;
      card.classList.toggle("is-done", done === card._tasks.length);
    });
    const done = allTasks.filter((t) => t.input.checked).length;
    const percent = Math.round((done / allTasks.length) * 100);
    fill.style.width = `${percent}%`;
    bar.setAttribute("aria-valuenow", String(percent));
    summary.textContent = `پیشرفت: ${fa(done)} از ${fa(allTasks.length)} کار (${fa(percent)}٪)` +
      (storageWorks ? " — در همین مرورگر ذخیره می‌شود." : " — این مرورگر اجازهٔ ذخیره نمی‌دهد.");
  }
  refresh();
})();
