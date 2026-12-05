---
name: lecture-slides
description: "[role: study.lecture] Produce self-contained HTML lessons and quiz banks from lecture slides, including keyword cards, MCQs, written questions, and a cheat sheet. Mode: do. Use for lecture lessons or exam-prep material. Do NOT use for interactive tutoring ([role: study.tutor]), mastery drilling ([role: study.drill]), or workspace lessons ([role: study.workspace])."
---

# Lecture Slides

Mode: **do** — produce the material. Teaching the learner with it happens in another skill.

## Role boundary

| Request                                                                         | Skill                     |
| ------------------------------------------------------------------------------- | ------------------------- |
| "Write the lesson for lecture 04", "make a quiz bank", "update the cheat sheet" | this skill                |
| "Teach me lecture 04", "quiz me", "explain this slide"                          | `[role: study.tutor]`     |
| "Drill me to mastery", spaced review, final assessment                          | `[role: study.drill]`     |
| A generic on-disk teaching workspace, invoked by name                           | `[role: study.workspace]` |
| Review or debug lab code                                                        | `[role: code.tutor]`      |
| A stand-alone mind map image (for Notion, a doc, chat)                          | `[role: util.mindmap]`    |

If the user wants to be taught rather than handed material, say so and hand over; do not blend
both jobs in one response.

## Workspace

Course state and generated material are the deliverable itself: they live **outside this skill
folder**, in the user's public course-site repo, one folder per course:
`~/repo/minhh-nguyen.github.io/ws26-27/<course>/` (`<course>` = the short course code, e.g.
`fomo`, `pmpp`). Never write state or output into this skill folder or into the project you are
working in. If that repo does not exist, tell the user and stop.

Read these in the course folder before writing anything:

- `MISSION.md` — why the learner studies, deadline, grade target, constraints.
- `NOTES.md` — learner preferences, format overrides, course plan, working notes.
- `RESOURCES.md` — trusted sources with versions and dates.

A new course folder is created by `template/new-course.sh` (see
[`references/workspace-format.md`](references/workspace-format.md#new-course)). If any `<...>`
placeholder remains, or a file is missing, run the setup interview before generating material.
`examples/fomo/` in this skill holds one representative lesson and its cheat sheet. Never copy an
example's facts into a new course.

Sources live in the site repo under `src/ws26-27/<course>/`, mirroring the course folders; written
below as `src/`. The site header and footer live in `template/header.html`.

Generated material, relative to the course folder:

```
lessons/NNNN-<slug>.html        one self-contained lesson per deck
cheat-sheets/lNN-<slug>.html    one cheat sheet per deck (alias for reference/)
assets/                         copy of this skill's style.css, quiz.js, identical in every course
```

Each course has its own folder; switching course means switching folder, nothing is archived.

## Course setup

Run this once per course, or whenever a state file is still a template. First create the course
folder if it is missing: `template/new-course.sh <slug> "<Course Title>" "<Badge Label>" ["<lede>"]`
(see [`references/workspace-format.md`](references/workspace-format.md#new-course); it prints the
manual site-wide steps to do afterward). Ask one question at a time, then write the answers into
the course folder's three files:

1. Course name, university, term; exam date and grade target.
2. Where the slides, exercises, and past exams live (path or URL).
3. Current position: which lectures are already covered, which are behind.
4. Time per week and preferred style (lesson then questions, Socratic, both).
5. Language rule (prompt language → answer language; which terms stay English).
6. Constraints: labs that forbid AI help, topics explicitly out of scope.

Do not generate a lesson while the mission still contains placeholders.

## Workflow

1. **Read the state.** Resolve the course folder `~/repo/minhh-nguyen.github.io/ws26-27/<course>/`, then read its
   `MISSION.md`, `NOTES.md`, `RESOURCES.md`. If the folder is missing or a placeholder remains, run
   the setup interview first. If the course or deck is unclear, ask before generating.
2. **Retrieve the deck cheaply.** Follow
   [`references/lecture-materials.md`](references/lecture-materials.md): the user's Markdown in
   `raw/<course>/` of the site repo comes first and replaces the sidecar and the PDF; only without
   it: course index → the deck's page-tagged text sidecar → PDF pages only for figures and formulas.
   Never load a whole PDF; never read a textbook sidecar. Note the page number for every fact.
3. **Create the sources:** `uv run ~/.claude/skills/lecture-slides/scripts/render.py new <course> <lecture> <slug> "<Topic>"`
   (it picks the number, fills the front matter and writes every section).
4. **Fill them in,** following [`references/source-format.md`](references/source-format.md): read that
   one file, not the templates' output or the HTML.
5. **Build:** `uv run ~/.claude/skills/lecture-slides/scripts/render.py <lesson source>` renders the
   lesson and cheat sheet and updates the course index. Fix `check:` / `error:` lines and rerun. Do not
   open the HTML.
6. **Add the deck's other pages** the same way (one per deck, plus practice lessons and references
   per course): `render.py page <course> lecture <slug> "<Topic>" <lecture>`,
   `render.py page <course> practice <slug> "<Question it answers>"`,
   `render.py page <course> reference <slug> "<Title>"`, and `render.py glossary <course>` for a
   glossary built from every lesson's keywords. Fill the source, then build it with
   `render.py <source>`: the page lands in `lectures/`, `lessons/` or `reference/` and gets a row in
   its index table. `examples/fomo/` shows one of each.
7. **Update the workspace.** Append a short dated entry to `NOTES.md`; add a newly checked source to
   `RESOURCES.md`.

## Hard rules

- Fixed section order: win → mind map → keyword strip → 5–6 keyword sections with MCQs → worked exam
  question → recall drill → True/False → What-is → Calculations → written exam → Read next.
- Counts per lesson: 4 MCQs per keyword section, 16–20 True/False, 16 What-is, 10 calculations,
  8 written questions. A course whose `NOTES.md` says `bank: 20` uses that front matter instead:
  20 per format, 10 `[easy]` and 10 `[hard]`. A course whose `NOTES.md` says `practice: yes` (a
  language course) asks exercises only, no theory: 4 usage MCQs per section, 40 exercises (gap fill,
  word order, translation), 8 writing tasks, no True/False or What-is; `new` then uses
  `assets/templates/practice.md`.
- A slide that is a diagram (an SM, a memory hierarchy, a pipeline, a timeline) is redrawn as a
  ` ```figure ` block (Mermaid source, a few hundred bytes), never as a copied image.
- Every factual sentence carries a `[[p.N]]` citation. Never invent a number, page, or formula.
- Output HTML comes only from `scripts/render.py`; no hand-written HTML, CSS, or JS. Pages that are
  not decks get the shared header, theme and stylesheet from `scripts/chrome.py`.
- Answer options are shuffled on every page load. An explanation that names a position
  ("Option B") keeps its question fixed, so prefer naming the option's content.
- The only external script is the pinned Mermaid bundle that renders the mind map; no other CDN or
  remote asset.
- Written exam answers stay out of the source; they are graded in chat.
- A course `index.html` (or `index.md`) holds the course name and lists of pages, nothing else: no
  goal, no how-to-study text, no links to `MISSION.md`, `NOTES.md` or `RESOURCES.md`. Every course
  index has the same layout as PMPP: tables `## Lessons`, `## Cheat sheets`, `## Practice lessons`,
  `## Reference`, `## Lectures`, then course-specific tables (exercise guides, Exercise 1 map),
  all with the columns Type | Page | Core content | Details. The build adds each new lesson and
  cheat sheet to the first two; add the other rows by hand.
- Every course has, per deck, a lecture page (`lectures/NN-slug.html`), plus practice lessons
  (worked steps + exercises, one per skill, and an interleaved review) and references (numbers and
  formulas, glossary, slide checklist). These are `kind: page` sources (see `source-format.md`).
  Read the deck before writing them, and look at the page image of any slide that is only a figure.
- No lab solutions. Respect the lab rules recorded in `MISSION.md`; concepts only.
- All contents must be in English (user will mention in specific case); keep technical terms in English with a short gloss.
- Never delete or renumber an existing lesson without asking.

## Token cost

- Write content only; the two `render.py` commands do the rest, including the course index.
- Load only `source-format.md` to write. Never read the templates' output, the HTML, or `examples/`.
- Target size: a lesson source around 15 KB, a cheat-sheet source around 4 KB. Well over that means the
  deck should be split or the prose is padded. Never drop required questions to meet it.

## References

| Task                                                       | Load                                                                 |
| ---------------------------------------------------------- | -------------------------------------------------------------------- |
| Finding the deck and its pages without reading whole PDFs  | [`references/lecture-materials.md`](references/lecture-materials.md) |
| Writing a lesson or cheat sheet (syntax and content rules) | [`references/source-format.md`](references/source-format.md)         |
| MISSION/NOTES/RESOURCES structure, new course              | [`references/workspace-format.md`](references/workspace-format.md)   |

## Finish checklist

- [ ] The build exited `0`.
- [ ] Every citation points to a real deck page; every keyword has at least one question.
- [ ] `NOTES.md` has a dated entry; nothing was written into the skill folder.
- [ ] After changing `scripts/`, `uv run scripts/test_render.py` passes.

## Memory

Before finishing, check: did any command or test fail? Did the user correct you? If yes, save one lesson about the mistake and the fix.

Before you start, call memory_recall with the task, category="CATEGORY" and skill="SKILL_NAME".
When you learn something reusable while using this skill, call memory_save with category="CATEGORY" and skill="SKILL_NAME".
After using a recalled lesson, call memory_feedback to say whether it helped.
