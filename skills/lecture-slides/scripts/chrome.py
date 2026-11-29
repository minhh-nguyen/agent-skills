#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Give any course-site page the shared chrome: theme script, stylesheet, header, footer.

The header and footer come from <site>/template/header.html (one place to add a course).
Running it twice changes nothing.

    uv run scripts/chrome.py [--mindmap] [--assets <dir with style.css>] <page.html>...

--mindmap adds a Mermaid mind map to a lesson-like page that has none.
"""

from __future__ import annotations

import html
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

THEME_SCRIPT = (
    "<script>\n(function () {\n    try {\n"
    '        var t = localStorage.getItem("theme");\n'
    '        if (t !== "light" && t !== "dark") {\n'
    '            t = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";\n'
    "        }\n"
    '        document.documentElement.setAttribute("data-theme", t);\n'
    "    } catch (e) {}\n})();\n</script>\n"
)
THEME_JS = '<script src="/assets/theme.js?v=2" defer></script>\n'
ICON = '<link rel="icon" href="/assets/favicon.ico">\n'
ICON_RE = re.compile(r'[ \t]*<link[^>]+rel="icon"[^>]*>\n?')
OLD_CSS = re.compile(r'[ \t]*<link[^>]+href="(?:[^"]*/)?(?:course|components|style)\.css[^"]*"[^>]*>\n?')
OLD_JS = re.compile(r'[ \t]*<script[^>]+src="(?:[^"]*/)?(?:course|bq|quiz)\.js[^"]*"[^>]*></script>\n?')
THEME_JS_RE = re.compile(r'[ \t]*<script[^>]+src="/assets/theme\.js[^"]*"[^>]*></script>\n?')
HEADER = re.compile(r'\n?<header class="site-header">.*?</header>\n?', re.S)
FOOTER = re.compile(r'\n?<footer class="site-footer">.*?</footer>\n?', re.S)


def find_site(path: Path) -> Path | None:
    """The nearest parent that holds template/header.html."""
    for parent in path.resolve().parents:
        if (parent / "template" / "header.html").is_file():
            return parent
    return None


def current(header: str, url_path: str) -> str:
    """Mark the nav link with the longest href that prefixes this page's path."""
    header = header.replace(' aria-current="page"', "")
    hrefs = [h for h in re.findall(r'<a href="(/[^"]*/)"', header) if url_path.startswith(h)]
    if not hrefs:
        return header
    best = max(hrefs, key=len)
    return header.replace(f'<a href="{best}"', f'<a href="{best}" aria-current="page"')


def apply_chrome(page: str, chrome: str, url_path: str, style_href: str) -> str:
    header = current(HEADER.search(chrome).group(0).strip(), url_path)
    footer = FOOTER.search(chrome).group(0).strip()
    quiz_src = style_href.replace("style.css", "quiz.js")
    needs_quiz = bool(OLD_JS.search(page))

    if "<head" not in page:
        page = f"<head>\n</head>\n{page}"
    if 'localStorage.getItem("theme")' not in page:
        page = re.sub(r"<head[^>]*>\n?", lambda m: m.group(0).rstrip("\n") + "\n" + THEME_SCRIPT, page, count=1)

    page = ICON_RE.sub("", page)
    page = re.sub(r"<head[^>]*>\n?", lambda m: m.group(0).rstrip("\n") + "\n" + ICON, page, count=1)

    # drop and re-add as one block so a second run lands in the same order; the block goes
    # before any page-local <style>, so the page can still override the stylesheet
    page = THEME_JS_RE.sub("", OLD_JS.sub("", OLD_CSS.sub("", page)))
    block = f'<link rel="stylesheet" href="{style_href}">\n'
    if needs_quiz:
        block += f'<script src="{quiz_src}" defer></script>\n'
    block += THEME_JS
    at = re.search(r"^[ \t]*(?=<style|</head>)|<style|</head>", page, re.M).start()
    page = page[:at] + block + page[at:]

    page = FOOTER.sub("\n", HEADER.sub("\n", page))
    start = re.search(r"<main[^>]*>", page) or re.search(r"<body[^>]*>", page) or re.search(r"</head>", page)
    page = page[: start.end()] + f"\n{header}\n" + page[start.end() :].lstrip("\n")
    end = re.search(r"</main>|</body>", page)
    at = end.start() if end else len(page)
    return page[:at].rstrip("\n") + f"\n{footer}\n" + page[at:]


MERMAID_CDN = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"
MERMAID_INIT = (
    f'<script src="{MERMAID_CDN}"></script>\n'
    "<script>\n"
    "(function () {\n"
    "  if (!window.mermaid) return;\n"
    "  var dark = document.documentElement.getAttribute('data-theme') === 'dark';\n"
    "  mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', "
    "theme: dark ? 'dark' : 'default' });\n"
    "  mermaid.run({ querySelector: '.mermaid' }).catch(function (e) { "
    "console.error('mermaid:', e); });\n"
    "})();\n"
    "</script>"
)


def mm_label(text: str) -> str:
    """Make text safe inside a Mermaid mindmap `["..."]` label."""
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    text = re.sub(r"\s+", " ", text).strip().replace("*", "").replace("`", "")
    return (
        text.replace("\\", "/")
        .replace('"', "'")
        .replace("[", "(")
        .replace("]", ")")
    )


def mermaid_block(title: str, branches: list[tuple[str, list[str]]]) -> str:
    lines = ["mindmap", f'  root["{mm_label(title)}"]']
    for i, (branch, leaves) in enumerate(branches, 1):
        lines.append(f'    s{i}["{mm_label(branch)}"]')
        lines += [f'      k{i}_{j}["{mm_label(leaf)}"]' for j, leaf in enumerate(leaves, 1)]
    source = html.escape("\n".join(lines))
    return f'<div class="mm">\n<div class="mm-canvas">\n<pre class="mermaid">\n{source}\n</pre>\n</div>\n</div>'


class _Outline(HTMLParser):
    """(depth, text) of the list items of a list mind map, or of the h1-h3 headings."""

    def __init__(self, tags: tuple[str, ...]):
        super().__init__()
        self.tags, self.items, self.open, self.depth, self.skip = tags, [], False, 0, 0

    def handle_starttag(self, tag, attrs):
        if tag == "ul":
            self.open, self.depth = False, self.depth + 1
        elif tag == "span" and (self.skip or "cite" in (dict(attrs).get("class") or "")):
            self.skip += 1
        elif tag in self.tags:
            self.items.append([self.depth if tag == "li" else int(tag[1]), ""])
            self.open = True

    def handle_endtag(self, tag):
        if tag == "ul":
            self.depth -= 1
        elif tag == "span" and self.skip:
            self.skip -= 1
        elif tag in self.tags:
            self.open = False

    def handle_data(self, data):
        if self.open and not self.skip:
            self.items[-1][1] += data


LIST_MAP = re.compile(r'<div class="mm">(?:(?!</div>).)*?<ul>(?:(?!</div>).)*</div>', re.S)


def add_mindmap(page: str) -> str:
    """Give a hand-written page a Mermaid mind map: from its list mind map, else its headings."""
    if 'class="mm-canvas"' in page:
        return page
    old = LIST_MAP.search(page)
    parser = _Outline(("li",) if old else ("h1", "h2", "h3"))
    parser.feed(old.group(0) if old else page)
    items = [(level, text.strip()) for level, text in parser.items]
    # levels are 1 (title), 2 (branch), 3 (leaf) for both kinds of input
    title = next((text for level, text in items if level == 1), "")
    branches: list[tuple[str, list[str]]] = []
    for level, text in items:
        if level == 2:
            branches.append((text, []))
        elif level == 3 and branches:
            branches[-1][1].append(text)
    if not title or len(branches) < 2:
        return page
    block = mermaid_block(title, branches)
    if old:
        page = page[: old.start()] + block + page[old.end() :]
    else:
        at = re.search(r"<h2[\s>]", page).start()
        page = page[:at] + block + "\n\n" + page[at:]
    end = page.rfind("</body>")
    end = len(page) if end < 0 else end
    return page[:end] + MERMAID_INIT + "\n" + page[end:]


def find_assets(page: Path, text: str, site: Path) -> Path | None:
    """The folder of the stylesheet the page already links, else the nearest assets/ above it."""
    for href in re.findall(r'<link[^>]+href="([^"?]*style\.css)', text):
        if (page.parent / href).is_file():
            return (page.parent / href).resolve().parent
    return next((p / "assets" for p in page.parents if p != site and (p / "assets" / "style.css").is_file()), None)


def chrome_file(path: Path, assets: Path | None = None, mindmap: bool = False) -> None:
    path = path.resolve()
    site = find_site(path)
    if site is None:
        sys.exit(f"error: no template/header.html above {path}")
    rel = path.relative_to(site)
    old = path.read_text(encoding="utf-8")
    assets = assets.resolve() if assets else find_assets(path, old, site)
    if assets is None:
        sys.exit(f"error: no assets/style.css for {path}; pass --assets DIR")
    new = apply_chrome(
        old,
        (site / "template" / "header.html").read_text(encoding="utf-8"),
        "/" + rel.as_posix(),
        os.path.relpath(assets / "style.css", path.parent),
    )
    if mindmap:
        new = add_mindmap(new)
    if new != old:
        path.write_text(new, encoding="utf-8")
        print(f"updated {rel}")


if __name__ == "__main__":
    args, assets, mindmap = sys.argv[1:], None, False
    if args[:1] == ["--mindmap"]:
        mindmap, args = True, args[1:]
    if args[:1] == ["--assets"]:
        assets, args = Path(args[1]), args[2:]
    for arg in args:
        chrome_file(Path(arg), assets, mindmap)
