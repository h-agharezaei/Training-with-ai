"""Build every generated HTML page of the site (standard library only).

    python3 tools/build_site.py          # write pages
    python3 tools/build_site.py --check  # fail if any generated page is stale

Generates:
  * index.html for the hub READMEs listed in HUBS below
  * Quant lessons 2-10 (delegates to quant-developer/tools/build_lessons.py)
  * sw.js, the offline service worker (see tools/pwa.py); its cache version
    changes whenever any site file changes, so run this after every edit

--check also fails if a hand-written page lacks the PWA <head> lines.

README.md files stay the source of truth; edit them, then rebuild.
The root index.html (landing page) is hand-written and not generated.
"""

from __future__ import annotations

import html
import importlib.util
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
from mdlite import render_sections  # noqa: E402
from pwa import head_tags, service_worker  # noqa: E402

# source README → (eyebrow, track stylesheet relative to repo root or None)
HUBS = {
    "english/README.md": ("مسیر انگلیسی کاری", "english/assets/lessons.css"),
    "quant-developer/README.md": ("مسیر فنی Quant Developer", "quant-developer/assets/lesson.css"),
    "quant-developer/code/README.md": ("مسیر فنی · کد اجرایی", "quant-developer/assets/lesson.css"),
    "quant-developer/code/data/README.md": ("مسیر فنی · دادهٔ نمونه", "quant-developer/assets/lesson.css"),
}

PAGE = """<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | آموزش Quant Developer</title>
  <link rel="stylesheet" href="{root}assets/site.css">
{track_css}{pwa}</head>
<body>
  <!-- Generated from README.md by tools/build_site.py — edit README.md, not this file. -->
  <header class="hero">
    <div class="page">
      <div class="eyebrow">{eyebrow}</div>
      <h1>{title}</h1>
      <a class="hero-link" href="{root}index.html">← صفحهٔ اصلی</a>
    </div>
  </header>

  <main class="page prose">
{body}
    <nav class="nav">
      <a href="{root}study-plan.html">برنامهٔ مطالعاتی</a>
      <a href="{root}glossary.html">واژه‌نامه</a>
      <a href="{root}index.html">صفحهٔ اصلی</a>
    </nav>
  </main>
  <footer class="page">این صفحه از README.md همین پوشه ساخته شده است.</footer>
</body>
</html>
"""


def rel(from_dir: Path, target: Path) -> str:
    return Path(os.path.relpath(target, from_dir)).as_posix()


def build_hubs() -> dict[Path, str]:
    pages = {}
    for source_name, (eyebrow, track_css) in HUBS.items():
        source = REPO / source_name
        folder = source.parent
        title, body = render_sections(source.read_text(encoding="utf-8"))
        root = rel(folder, REPO)
        root = "" if root == "." else root + "/"
        css = f'  <link rel="stylesheet" href="{rel(folder, REPO / track_css)}">\n' if track_css else ""
        pages[folder / "index.html"] = PAGE.format(
            title=html.escape(title), eyebrow=html.escape(eyebrow), root=root, track_css=css, pwa=head_tags(root), body=body)
    return pages


def load_lesson_builder():
    path = REPO / "quant-developer/tools/build_lessons.py"
    spec = importlib.util.spec_from_file_location("build_lessons", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def missing_head_tags() -> list[Path]:
    """Every page must carry the manifest/icon/service-worker lines."""
    missing = []
    for page in sorted(REPO.rglob("*.html")):
        rel_parts = page.relative_to(REPO).parts
        if any(part.startswith(".") or part in {"tools", "__pycache__"} for part in rel_parts):
            continue
        root = rel(page.parent, REPO)
        root = "" if root == "." else root + "/"
        if head_tags(root) not in page.read_text(encoding="utf-8"):
            missing.append(page)
    return missing


def main(argv: list[str]) -> int:
    check = "--check" in argv
    pages = {**build_hubs(), **load_lesson_builder().build()}
    # sw.js hashes every site file, so build it from the pages generated above.
    pages[REPO / "sw.js"] = service_worker(overrides=pages)
    stale = []
    for path, content in sorted(pages.items()):
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == content:
            continue
        if check:
            stale.append(path)
        else:
            path.write_text(content, encoding="utf-8")
            print(f"wrote {path.relative_to(REPO)}")
    missing = missing_head_tags()
    if missing:
        print("Missing PWA <head> lines (copy them from tools/pwa.py head_tags):",
              *[f"  {p.relative_to(REPO)}" for p in missing], sep="\n")
    if check:
        if stale:
            print("Out of date (run python3 tools/build_site.py):", *[f"  {p.relative_to(REPO)}" for p in stale], sep="\n")
        if stale or missing:
            return 1
        print(f"All {len(pages)} generated files are up to date; every page has the PWA <head> lines.")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
