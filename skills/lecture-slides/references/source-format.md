# Source Format

The only format reference needed to write a lesson. The script owns all HTML: never write, patch or
re-read it.

```sh
uv run ~/.claude/skills/lecture-slides/scripts/render.py new <course> <lecture> <slug> "<Topic>"
uv run ~/.claude/skills/lecture-slides/scripts/render.py <the lesson source it printed>
```

`new` writes both sources with the front matter and every section in place: fill in the placeholders.
The second command renders the lesson and its cheat sheet and adds the row to the course index.
Exit `0` = done; `1` = written, fix the `check:` lines and run again; `2` = `error:`, nothing written.

## Front matter to fill

`title` (a claim), `subtitle` (what the learner can do afterwards), `win` (the exam question this
lesson makes answerable), `minutes`. Everything else is filled by `new`.
Optional: `next`, `next_title`, `prev`, `prev_title`, `slides`, `links`, `progress: yes`, `footer`,
`exam_note`, `page_title`, `bank: 20`, `assets`, `out`.

## Body

Markdown headings (`## 1 · Topic`), paragraphs, lists, tables. Citations: `[[p.12]]`, `[[pp.27, 29]]`;
a paragraph that is only a citation labels the table above it. Fenced blocks, fields split by `|`,
multi-line items split by a blank line:

| Block | One item |
|---|---|
| `keywords` | `slug \| term \| alt (may be empty) \| definition [[p.N]] \| why it matters` |
| `mcq` | `Q:` / three (or four) `- ` options / `A:` option number / `Why:` |
| `steps` | `Step 1: what to compute \| answer`; optional last line `Key: pattern` |
| `recall` | leave empty (one per keyword is generated) |
| `tf` | `T` or `F` `\| statement \| explanation [[p.N]]` |
| `whatis` | `the thing \| answer [[p.N]]` |
| `calc` | `Q:` / `S:`; optional `N: number \| tolerance` (decimal point) for an answer box |
| `code` | `Q:` / `S:` for "read the code" |
| `exam` | `Explain why \| question` (verb first) |
| `math` | one formula per line |
| `figure` | first line: caption with its `[[p.N]]`; the rest: Mermaid source (`flowchart`, `block-beta`, `sequenceDiagram`, `xychart-beta`) redrawing a slide figure: units, arrows, numbers |

`[easy] ` / `[hard] ` before a question adds a badge. A literal `|` is `\|`. Multi-line code in a field
is `<pre>…</pre>` on one line with newlines as `&#10;`. The mind map, keyword strip, breadcrumb, header
and footer are generated: never write them.

## Content rules

- Section order is the template's. 10–16 keywords in 5–6 sections, 4 MCQs per section. More keywords
  means two lessons.
- Counts: 16–20 True/False, 16 What-is, 10 calculations, 8 written (explain, compare, argue/design,
  transfer, two each). With `bank: 20`: 20 per format, 10 `[easy]` and 10 `[hard]`.
- With `practice: yes` (language courses): exercises only, never theory. MCQs ask what to say or
  which sentence is correct, not what a word "is"; 40 `calc` exercises (gap fill, word order,
  translation, ask about the underlined part); 8 `Write`/`Translate` tasks; no `tf` or `whatis`.
- Every factual sentence has a page citation. Never invent a number, page or formula.
- One idea per sentence. Terms exactly as the deck uses them. `alt` = number, range or expansion.
- Distractors are plausible mistakes; vary the correct position; no answer hinted in a question.
  Explanations name the option's content, not "Option B" (options are shuffled on every load).
- Every keyword appears in an MCQ, True/False, What-is or exercise item. Calculations use only formulas the
  lesson taught: formula, substitution, unit, result.
- Written exam answers stay out of the source. No lab solutions.

## Cheat sheet

Two printed pages: the deck compressed, grouped by concept, every line with a page number
(`pp.N–M` for ranges), tables for comparisons, `math` for formulas. End with the deck's own
exam-style questions. No quizzes, no advice, no new claims.

## Lecture notes, practice lessons, references

Create the source with `render.py page <course> lecture|practice|reference <slug> "<Title>" [<lecture>]`
(templates `assets/templates/page-*.md`), or `render.py glossary <course>`; the build adds the
page's row to its index table. `kind: page` renders a free-layout page with the site chrome, a mind map from its `##`/`###` headings
and quiz support, without count checks. Front matter: `section` (Lectures, Practice lessons or
Reference: the breadcrumb), `course`, `lecture`, `topic`, `title`, `subtitle`, optional `win`, and
`out` (required, relative to the course folder: `lectures/01-storage.html`,
`lessons/0008-storage-io-math.html`, `reference/glossary.html`). All blocks work; cite across decks
as `[[L02 p.14]]`. A practice lesson: rule table → worked `steps` → `calc` exercises with `N:` →
two MCQs. With `practice: yes`, `calc` items are labelled "Exercise".

## Pages that are not decks

`uv run …/scripts/chrome.py [--mindmap] <page.html>` gives a hand-written page the shared theme,
header, footer, stylesheet and (optionally) a mind map from its headings. Its assets must already
exist; `--assets <dir>` names them.
