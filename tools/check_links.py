"""Check every relative link in the site's HTML pages (standard library only).

    python3 tools/check_links.py

Fails when a link
  * points to a file that does not exist,
  * differs from the real file name only in letter case (works on macOS,
    breaks on GitHub Pages, which is case-sensitive), or
  * points to a Markdown file (GitHub Pages would not serve it as a page).

Links built by JavaScript are checked elsewhere: English lesson data by
english/tools/check-lessons.mjs.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

REPO = Path(__file__).resolve().parent.parent
ATTR = re.compile(r'\b(?:href|src)="([^"]+)"')
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def exact_case_exists(path: Path) -> bool:
    """True only if every component matches the on-disk name exactly."""
    try:
        relative = path.resolve().relative_to(REPO)
    except ValueError:
        return False
    current = REPO
    for part in relative.parts:
        if part not in os.listdir(current):
            return False
        current = current / part
    return True


def main() -> int:
    problems, checked = [], 0
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith(".html"):
                continue
            page = Path(root) / name
            for url in ATTR.findall(page.read_text(encoding="utf-8")):
                parts = urlsplit(url)
                if parts.scheme or url.startswith(("#", "//", "mailto:")) or "${" in url:
                    continue
                checked += 1
                target = (page.parent / unquote(parts.path)).resolve()
                where = f"{page.relative_to(REPO)} → {url}"
                if target.suffix == ".md":
                    problems.append(f"links to Markdown (not a page on GitHub Pages): {where}")
                elif not target.exists():
                    problems.append(f"missing target: {where}")
                elif not exact_case_exists(target):
                    problems.append(f"letter case differs from the file name: {where}")
    for problem in problems:
        print("✗", problem)
    print(f"{checked} links checked, {len(problems)} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
