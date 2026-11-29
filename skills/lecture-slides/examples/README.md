# Examples

One course kept as a format reference. Do not edit it while generating new material; real course
state and output live in `~/repo/minhh-nguyen.github.io/ws26-27/<course>/`, never here.
Open a file only when `references/source-format.md` leaves a question open, and read only the part
you need.

`fomo/` — Foundations of Modern Data Systems (TU Darmstadt, WS 2026/27), lecture 01, every page type:

| Page type | Source (`fomo/src/`) | Rendered |
| --- | --- | --- |
| Keyword lesson | `0001-storage-latency-math.md` | `lessons/0001-storage-latency-math.html` |
| Cheat sheet | `l01-storage.md` | `cheat-sheets/l01-storage.html` |
| Lecture notes | `lec01-storage.md` | `lectures/01-storage.html` |
| Practice lesson | `0008-storage-io-math.md` | `lessons/0008-storage-io-math.html` |
| Reference | `ref-numbers.md` | `reference/numbers.html` |
| Course index (PMPP layout) | — | `index.html` |

The index links to the whole course, so most of its links point to pages not copied here.
`fomo/assets` is a symlink to the skill's shared `assets/`, so the HTML keeps working with
`../assets/style.css` and `../assets/quiz.js`; the site header's `/assets/…` links need the site.
