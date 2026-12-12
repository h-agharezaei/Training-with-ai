"""Tiny Markdown → HTML converter for this workspace (standard library only).

Supports exactly what the READMEs and lessons use: #/##/### headings,
paragraphs, flat - and 1. lists, "- [ ]" checklists, fenced code blocks,
> blockquotes, pipe tables, and inline **bold**, `code` and [links](url).

Links to Markdown files are rewritten to the generated HTML pages, so the
same README reads well on GitHub and works as a page on GitHub Pages:
    X/README.md -> X/index.html,  README.md -> index.html,
    study-plan.md -> study-plan.html
"""

from __future__ import annotations

import html
import re

INLINE = re.compile(r"`([^`]+)`|\*\*(.+?)\*\*|\[([^\]]+)\]\(([^)\s]+)\)")
BLOCK_START = re.compile(r"^(#{1,3}\s|```|- |\d+\. |>|\|)")


def rewrite_link(url: str) -> str:
    if re.match(r"^[a-z]+:", url):
        return url
    url = re.sub(r"(^|/)README\.md(#.*)?$", lambda m: f"{m.group(1)}index.html{m.group(2) or ''}", url)
    url = re.sub(r"(^|/)study-plan\.md(#.*)?$", lambda m: f"{m.group(1)}study-plan.html{m.group(2) or ''}", url)
    return url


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


def _cells(row: str) -> list[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def blocks(markdown: str):
    """Yield (kind, payload) for each block in the supported subset."""
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            lang, body = line[3:].strip(), []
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
        if line.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i][1:].strip())
                i += 1
            yield "quote", " ".join(quote)
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{3,}", lines[i + 1]):
            header = _cells(line)
            rows = []
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            yield "table", (header, rows)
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
        while i < len(lines) and lines[i].strip() and not BLOCK_START.match(lines[i]):
            para.append(lines[i].strip())
            i += 1
        yield "p", " ".join(para)


def render_block(kind: str, payload) -> str:
    """HTML for one non-heading block."""
    if kind == "p":
        return f"<p>{inline(payload)}</p>"
    if kind == "quote":
        return f'<blockquote class="callout">{inline(payload)}</blockquote>'
    if kind in ("ul", "ol"):
        if kind == "ul" and all(item.startswith("[ ] ") for item in payload):
            return '<ul class="checklist">' + "".join(f"<li>{inline(item[4:])}</li>" for item in payload) + "</ul>"
        return f"<{kind}>" + "".join(f"<li>{inline(item)}</li>" for item in payload) + f"</{kind}>"
    if kind == "code":
        lang, body = payload
        css = f' class="language-{html.escape(lang)}"' if lang else ""
        return f"<pre><code{css}>{html.escape(body, quote=False)}</code></pre>"
    if kind == "table":
        header, rows = payload
        head = "".join(f"<th>{inline(cell)}</th>" for cell in header)
        body = "".join("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>" for row in rows)
        return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    raise ValueError(f"unknown block kind: {kind}")


ANSWER_HEADING = re.compile(r"^(پاسخ|معیار قبولی)")


def render_sections(markdown: str) -> tuple[str, str]:
    """Return (h1 title, HTML) with one <section> per ## heading.

    Sections titled «هدف…» get class "goals", «تمرین اجرایی» gets "hands-on",
    and ### headings starting with «پاسخ» or «معیار قبولی» open a collapsed
    <details> block that runs until the next heading.
    """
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
        else:
            current.append(render_block(kind, payload))
    close_details()
    for section in sections:
        section.append("</section>")
    return title, "\n".join("\n".join(section) for section in sections)
