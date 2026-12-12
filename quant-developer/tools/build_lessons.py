"""Build HTML pages for Quant lessons 2-10 from their README.md files.

README.md stays the source of truth (readable on GitHub and in the editor);
index.html next to it is generated. Run from anywhere:

    python3 quant-developer/tools/build_lessons.py          # write index.html files
    python3 quant-developer/tools/build_lessons.py --check  # fail if any is out of date

Markdown is converted by the shared tools/mdlite.py (see its docstring for the
supported subset).
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

QUANT = Path(__file__).resolve().parent.parent
LESSONS = QUANT / "lessons"
PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

REPO = QUANT.parent
sys.path.insert(0, str(REPO / "tools"))
from mdlite import render_sections as render_body  # noqa: E402
from pwa import head_tags  # noqa: E402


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
{pwa}</head>
<body>
  <!-- Generated from README.md by quant-developer/tools/build_lessons.py — edit README.md, not this file. -->
  <header class="hero">
    <div class="page">
      <div class="eyebrow">مسیر فنی Quant Developer · درس {number_fa} · هفتهٔ {number_fa}</div>
      <h1>{heading}</h1>
      <p>{summary}</p>
      <a class="hero-link" href="../../index.html">← نقشهٔ راه Quant Developer</a>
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
            pwa=head_tags("../../../"),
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
