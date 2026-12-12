/* Renders window.GLOSSARY (assets/glossary-data.js) into glossary.html. */
(function () {
  "use strict";

  const ENGLISH = {
    1: "01-workplace-english", 2: "02-quant-developer", 3: "03-clarifying-requirements",
    4: "04-reporting-data-quality", 5: "05-explaining-statistics", 6: "06-backtest-assumptions",
    7: "07-discussing-risk", 8: "08-system-design", 9: "09-testing-and-performance",
    10: "10-code-review", 11: "11-project-presentation",
  };
  const QUANT = {
    1: "01-role-and-workflow", 2: "02-python-basics", 3: "03-market-data",
    4: "04-statistics-and-returns", 5: "05-backtesting", 6: "06-risk-and-evaluation",
    7: "07-system-design", 8: "08-testing-and-operations", 9: "09-performance", 10: "10-capstone",
  };
  const PERSIAN = "۰۱۲۳۴۵۶۷۸۹";
  const fa = (n) => String(n).replace(/\d/g, (d) => PERSIAN[d]);

  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs || {})) {
      if (value == null || value === false) continue;
      if (key === "class") node.className = value;
      else if (key === "text") node.textContent = value;
      else node.setAttribute(key, value);
    }
    for (const child of children.flat(Infinity)) if (child != null && child !== false) node.append(child);
    return node;
  }
  const say = (text) => (window.Speech && window.Speech.supported ? window.Speech.buttons(text) : null);

  const entries = (window.GLOSSARY || []).slice().sort((a, b) => a.term.localeCompare(b.term, "en"));
  const categories = [...new Set(entries.map((e) => e.category))];

  const search = document.getElementById("glossary-search");
  const chips = document.getElementById("glossary-categories");
  const list = document.getElementById("glossary-list");
  const count = document.getElementById("glossary-count");
  let active = "all";

  function lessonLinks(numbers, map, prefix, label) {
    if (!numbers || !numbers.length) return null;
    return el("span", { class: "glossary-links" }, `${label}: `,
      numbers.map((n, i) => [i ? "، " : null, el("a", { href: `${prefix}/${map[n]}/index.html`, text: `درس ${fa(n)}` })]));
  }

  const cards = entries.map((entry) => {
    const card = el("article", { class: "glossary-card", id: entry.term.toLowerCase().replace(/[^a-z0-9]+/g, "-") },
      el("div", { class: "glossary-head" },
        el("h2", { lang: "en", dir: "ltr", text: entry.term }),
        say(entry.term),
        el("span", { class: "category", text: entry.category })),
      el("p", { class: "glossary-fa", text: entry.fa }),
      el("p", { class: "glossary-def", text: entry.definition }),
      el("div", { class: "glossary-example" },
        el("span", { lang: "en", dir: "ltr", text: entry.example }),
        say(entry.example)),
      el("p", { class: "glossary-refs" },
        lessonLinks(entry.english, ENGLISH, "./english", "انگلیسی"),
        lessonLinks(entry.quant, QUANT, "./quant-developer/lessons", "فنی")));
    card._haystack = [entry.term, entry.fa, entry.definition, entry.example, entry.category].join(" ").toLowerCase();
    card._category = entry.category;
    return card;
  });
  list.append(...cards);

  function chip(value, label) {
    const button = el("button", { type: "button", class: "chip", "aria-pressed": String(value === active), text: label });
    button.addEventListener("click", () => {
      active = value;
      chips.querySelectorAll(".chip").forEach((c) => c.setAttribute("aria-pressed", String(c === button)));
      apply();
    });
    return button;
  }
  chips.append(chip("all", "همه"), ...categories.map((c) => chip(c, c)));

  function apply() {
    const query = search.value.trim().toLowerCase();
    let shown = 0;
    cards.forEach((card) => {
      const visible = (active === "all" || card._category === active) && (!query || card._haystack.includes(query));
      card.hidden = !visible;
      if (visible) shown += 1;
    });
    count.textContent = shown ? `${fa(shown)} اصطلاح` : "اصطلاحی پیدا نشد.";
  }
  search.addEventListener("input", apply);
  apply();

  // Open a term directly with glossary.html#term-name.
  if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
})();
