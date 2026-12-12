"""Build HTML pages for Quant lessons 2-10 from their README.md files.

README.md stays the source of truth (readable on GitHub and in the editor);
index.html next to it is generated. Run from anywhere:

    python3 quant-developer/tools/build_lessons.py          # write index.html files
    python3 quant-developer/tools/build_lessons.py --check  # fail if any is out of date

Only the Markdown subset used by these lessons is supported: #/##/### headings,
paragraphs, flat - and 1. lists, "- [ ]" checklists, fenced code blocks, and
inline **bold**, `code` and [links](url). Anything else is rendered as text.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

QUANT = Path(__file__).resolve().parent.parent
LESSONS = QUANT / "lessons"
PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

INLINE = re.compile(r"`([^`]+)`|\*\*(.+?)\*\*|\[([^\]]+)\]\(([^)\s]+)\)")
ANSWER_HEADING = re.compile(r"^(پاسخ|معیار قبولی)")


def rewrite_link(url: str) -> str:
    """Point links at sibling lessons' README.md to their generated index.html."""
    return re.sub(r"(lessons/\d\d-[\w-]+|\.\./\d\d-[\w-]+)/README\.md$", r"\1/index.html", url)


def inline(text: str) -> str:
    out, pos = [], 0
    for match in INLINE.finditer(text):
        out.append(html.escape(text[pos:match.start()], quote=False))
        code, bold, label, url = match.groups()
        if code is not None:
            out.append(f"<code>{html.escape(code, quote=False)}</code>")
        elif bold is not None:
            out.append(f"<strong>{inline(bold)}</strong>")
        else:
            out.append(f'<a href="{html.escape(rewrite_link(url))}">{inline(label)}</a>')
        pos = match.end()
    out.append(html.escape(text[pos:], quote=False))
    return "".join(out)


def blocks(markdown: str):
    """Yield (kind, payload) blocks from the supported Markdown subset."""
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            lang = line[3:].strip()
            body = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            yield "code", (lang, "\n".join(body))
            i += 1
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            yield f"h{len(heading.group(1))}", heading.group(2).strip()
            i += 1
            continue
        if re.match(r"^- ", line) or re.match(r"^\d+\. ", line):
            ordered = bool(re.match(r"^\d+\. ", line))
            pattern = r"^\d+\. " if ordered else r"^- "
            items = []
            while i < len(lines) and re.match(pattern, lines[i]):
                items.append(re.sub(pattern, "", lines[i], count=1))
                i += 1
            yield ("ol" if ordered else "ul"), items
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,3}\s|```|- |\d+\. )", lines[i]):
            para.append(lines[i].strip())
            i += 1
        yield "p", " ".join(para)


def render_body(markdown: str) -> tuple[str, str]:
    """Return (lesson title, HTML for <main>)."""
    title = ""
    sections: list[list[str]] = []
    current: list[str] | None = None
    in_details = False

    def close_details():
        nonlocal in_details
        if in_details and current is not None:
            current.append("</details>")
        in_details = False

    for kind, payload in blocks(markdown):
        if kind == "h1":
            title = payload
            continue
        if kind == "h2":
            close_details()
            classes = []
            if payload.startswith("هدف"):
                classes.append("goals")
            if payload == "تمرین اجرایی":
                classes.append("hands-on")
            attr = f' class="{" ".join(classes)}"' if classes else ""
            current = [f"<section{attr}>", f"<h2>{inline(payload)}</h2>"]
            sections.append(current)
            continue
        if current is None:
            current = ["<section>"]
            sections.append(current)
        if kind == "h3":
            close_details()
            if ANSWER_HEADING.match(payload):
                current.append(f"<details><summary>{inline(payload)}</summary>")
                in_details = True
            else:
                current.append(f"<h3>{inline(payload)}</h3>")
        elif kind == "p":
            current.append(f"<p>{inline(payload)}</p>")
        elif kind in ("ul", "ol"):
            items = payload
            if kind == "ul" and all(item.startswith("[ ] ") for item in items):
                lis = "".join(f"<li>{inline(item[4:])}</li>" for item in items)
                current.append(f'<ul class="checklist">{lis}</ul>')
            else:
                lis = "".join(f"<li>{inline(item)}</li>" for item in items)
                current.append(f"<{kind}>{lis}</{kind}>")
        elif kind == "code":
            lang, body = payload
            css = f' class="language-{html.escape(lang)}"' if lang else ""
            current.append(f"<pre><code{css}>{html.escape(body, quote=False)}</code></pre>")
    close_details()
    for section in sections:
        section.append("</section>")
    return title, "\n".join("\n".join(section) for section in sections)


def roadmap_summaries() -> dict[str, str]:
    """Map lesson number → one-line summary from quant-developer/README.md."""
    text = (QUANT / "README.md").read_text(encoding="utf-8")
    summaries = {}
    for match in re.finditer(r"^(\d+)\. \*\*.+?\*\* — (.+?)\s*\[", text, flags=re.M):
        summaries[match.group(1).zfill(2)] = match.group(2).strip()
    return summaries


PAGE = """<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{description}">
  <title>{title} | Quant Developer</title>
  <link rel="stylesheet" href="../../../assets/site.css">
  <link rel="stylesheet" href="../../assets/lesson.css">
</head>
<body>
  <!-- Generated from README.md by quant-developer/tools/build_lessons.py — edit README.md, not this file. -->
  <header class="hero">
    <div class="page">
      <div class="eyebrow">مسیر فنی Quant Developer · درس {number_fa} · هفتهٔ {number_fa}</div>
      <h1>{heading}</h1>
      <p>{summary}</p>
      <a class="hero-link" href="../../README.md">← نقشهٔ راه Quant Developer</a>
    </div>
  </header>

  <main class="page prose">
{body}
    <nav class="lesson-nav" aria-label="پیمایش درس‌ها">
      {prev_link}
      <a href="../../../study-plan.html">برنامهٔ مطالعاتی</a>
      <a href="../../../glossary.html">واژه‌نامه</a>
      {next_link}
    </nav>
  </main>
  <footer class="page">مثال‌ها آموزشی‌اند و توصیهٔ سرمایه‌گذاری یا سیگنال معاملاتی نیستند.</footer>
</body>
</html>
"""


def lesson_heading(folder: Path) -> str:
    """Short title for nav links: the part after «درس N:»."""
    source = folder / "README.md"
    if source.exists():
        first = source.read_text(encoding="utf-8").splitlines()[0]
        return re.sub(r"^#\s*درس\s*[۰-۹\d]+\s*[:：]\s*", "", first).strip()
    match = re.search(r"<h1>(.*?)</h1>", (folder / "index.html").read_text(encoding="utf-8"), flags=re.S)
    return re.sub(r"<[^>]+>", "", match.group(1)).strip() if match else folder.name


def build() -> dict[Path, str]:
    folders = sorted(path for path in LESSONS.iterdir() if path.is_dir())
    summaries = roadmap_summaries()
    pages = {}
    for index, folder in enumerate(folders):
        source = folder / "README.md"
        if not source.exists():
            continue  # hand-written lesson (e.g. lesson 1)
        number = folder.name[:2]
        title, body = render_body(source.read_text(encoding="utf-8"))
        heading = re.sub(r"^درس\s*[۰-۹\d]+\s*[:：]\s*", "", title)
        prev_folder = folders[index - 1] if index > 0 else None
        next_folder = folders[index + 1] if index + 1 < len(folders) else None
        prev_link = (f'<a href="../{prev_folder.name}/index.html">→ درس قبل: {html.escape(lesson_heading(prev_folder))}</a>'
                     if prev_folder else "<span></span>")
        next_link = (f'<a href="../{next_folder.name}/index.html">درس بعد: {html.escape(lesson_heading(next_folder))} ←</a>'
                     if next_folder else "<span></span>")
        summary = summaries.get(number, "")
        pages[folder / "index.html"] = PAGE.format(
            title=html.escape(title),
            description=html.escape(f"{title} — {summary}"),
            number_fa=str(int(number)).translate(PERSIAN_DIGITS),
            heading=html.escape(heading),
            summary=html.escape(summary),
            body=body,  # not re-indented: whitespace inside <pre> is significant
            prev_link=prev_link,
            next_link=next_link,
        )
    return pages


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = []
    for path, content in build().items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == content:
            continue
        if check:
            stale.append(path)
        else:
            path.write_text(content, encoding="utf-8")
            print(f"wrote {path.relative_to(QUANT.parent)}")
    if check and stale:
        print("Out of date (run build_lessons.py):", *[str(p.relative_to(QUANT.parent)) for p in stale], sep="\n  ")
        return 1
    if check:
        print("All generated lessons are up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
