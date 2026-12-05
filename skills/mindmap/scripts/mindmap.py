"""Render a Markdown outline as a two-sided mind map PNG.

    uv run --with playwright python mindmap.py <outline.md> [-o out.png] [--width 1900]

Outline format (three levels, nothing else is read):

    # Root title
    ## Branch (p.6-17)
    - leaf
    - leaf

The root sits in the middle; branches are split into a left and a right column with about the
same number of leaves on each side, in outline order (left top to bottom, then right top to
bottom). Each leaf is a box stacked next to its branch, so nothing overlaps, and long text wraps.
The browser lays the boxes out; a small script then draws the curved connectors.
Needs Google Chrome (or `playwright install chromium`).
"""

import argparse
import html
import re
import sys
from pathlib import Path

COLORS = [
    "#e0a800",
    "#2e7d32",
    "#7b1fa2",
    "#c2185b",
    "#d84315",
    "#c62828",
    "#ef6c00",
    "#1565c0",
    "#00838f",
    "#5d4037",
]


def parse(text: str):
    root, branches = None, []
    for raw in text.splitlines():
        line = raw.strip()
        if m := re.match(r"^#\s+(.+)$", line):
            root = m.group(1).strip()
        elif m := re.match(r"^##\s+(.+)$", line):
            branches.append((m.group(1).strip(), []))
        elif m := re.match(r"^[-*]\s+(.+)$", line):
            if not branches:
                sys.exit(f"leaf before any '## branch': {line}")
            branches[-1][1].append(m.group(1).strip())
    if not root or not branches:
        sys.exit("outline needs '# Root' and at least one '## Branch'")
    return root, branches


def split_sides(branches):
    """First k branches go left so both sides carry about half the leaves."""
    weights = [max(1, len(leaves)) for _, leaves in branches]
    total, acc, k = sum(weights), 0, 0
    for w in weights:
        if acc + w / 2 > total / 2 and k > 0:
            break
        acc, k = acc + w, k + 1
    if k == len(branches) and len(branches) > 1:
        k -= 1
    return branches[:k], branches[k:]


def group_html(branches, offset):
    out = []
    for i, (name, leaves) in enumerate(branches):
        c = COLORS[(offset + i) % len(COLORS)]
        lv = "".join(
            f'<div class="leaf" style="border-color:{c}">{html.escape(t)}</div>'
            for t in leaves
        )
        out.append(
            f'<div class="group" style="--c:{c}"><div class="branch" style="background:{c}">'
            f'{html.escape(name)}</div><div class="leaves">{lv}</div></div>'
        )
    return "".join(out)


CSS = """
body { margin:0; background:#fff; font-family:-apple-system,"Helvetica Neue",Arial,sans-serif; }
.map { position:relative; display:flex; align-items:center; gap:110px; padding:28px 36px; width:max-content; }
.side { display:flex; flex-direction:column; gap:26px; }
.group { display:flex; align-items:center; gap:70px; }
.left .group { flex-direction:row-reverse; }
.leaves { display:flex; flex-direction:column; gap:8px; }
.leaf { border:2px solid; border-radius:8px; padding:6px 14px; font-size:15px; color:#222;
        background:#fff; max-width:360px; min-width:220px; text-align:center; line-height:1.3; }
.branch { color:#fff; font-weight:700; font-size:17px; border-radius:9px; padding:11px 18px;
          max-width:240px; text-align:center; line-height:1.25; }
.root { background:#0d1b4c; color:#fff; font-weight:700; font-size:22px; border-radius:10px;
        padding:16px 26px; max-width:240px; text-align:center; z-index:1; }
svg.wires { position:absolute; left:0; top:0; overflow:visible; pointer-events:none; }
.leaf, .branch, .root { position:relative; z-index:1; }
"""

JS = """
const map = document.querySelector('.map'), m = map.getBoundingClientRect();
const svg = document.querySelector('svg.wires');
svg.setAttribute('width', m.width); svg.setAttribute('height', m.height);
const box = e => { const r = e.getBoundingClientRect();
  return {l:r.left-m.left, r:r.right-m.left, y:(r.top+r.bottom)/2-m.top}; };
function wire(x1, y1, x2, y2, c, w) {
  const mx = (x1 + x2) / 2, p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  p.setAttribute('d', `M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`);
  p.setAttribute('stroke', c); p.setAttribute('stroke-width', w);
  p.setAttribute('fill', 'none'); p.setAttribute('opacity', '0.85'); svg.appendChild(p);
}
const root = box(document.querySelector('.root'));
for (const side of ['left', 'right']) {
  const L = side === 'left';
  for (const g of document.querySelectorAll(`.${side} .group`)) {
    const c = getComputedStyle(g).getPropertyValue('--c').trim();
    const b = box(g.querySelector('.branch'));
    wire(L ? root.l : root.r, root.y, L ? b.r : b.l, b.y, c, 4);
    for (const leaf of g.querySelectorAll('.leaf')) {
      const f = box(leaf);
      wire(L ? b.l : b.r, b.y, L ? f.r : f.l, f.y, c, 2);
    }
  }
}
"""


def build(root, branches):
    left, right = split_sides(branches)
    return (
        f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
        f'<div class="map"><svg class="wires"></svg>'
        f'<div class="side left">{group_html(left, 0)}</div>'
        f'<div class="root">{html.escape(root)}</div>'
        f'<div class="side right">{group_html(right, len(left))}</div>'
        f"</div><script>{JS}</script></body></html>"
    )


def render(page: str, out: Path, scale: float):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        pg = browser.new_page(
            viewport={"width": 1200, "height": 800}, device_scale_factor=scale
        )
        pg.set_content(page)
        pg.wait_for_selector("svg.wires path")
        pg.locator(".map").screenshot(path=str(out))
        browser.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("outline", type=Path)
    ap.add_argument(
        "-o", "--out", type=Path, help="PNG path (default: outline name + .png)"
    )
    ap.add_argument(
        "--scale", type=float, default=2, help="device pixel ratio (default 2)"
    )
    ap.add_argument(
        "--html", action="store_true", help="also write the HTML next to the PNG"
    )
    a = ap.parse_args()
    root, branches = parse(a.outline.read_text())
    out = a.out or a.outline.with_suffix(".png")
    page = build(root, branches)
    if a.html:
        out.with_suffix(".html").write_text(page)
    render(page, out, a.scale)
    n = sum(len(l) for _, l in branches)
    print(f"{out}  ({len(branches)} branches, {n} leaves)")


if __name__ == "__main__":
    main()
