# Workspace Format

The skill folder holds only the method: `SKILL.md`, `scripts/`, `references/`, `template/`,
`assets/`, and `examples/`. Course state and generated material are the deliverable itself, and
live in the user's public course-site repo, one folder per course:

```
~/repo/minhh-nguyen.github.io/
├── template/header.html          # header + footer of every course page (one place to add a course)
├── src/ws26-27/<course>/         # NNNN-<slug>.md, lNN-<slug>.md: what the agent writes
└── ws26-27/<course>/
    ├── index.html                # course name and lists of pages, nothing else
    ├── MISSION.md  NOTES.md  RESOURCES.md   # live state
    ├── assets/                   # style.css, quiz.js: copies of the skill's, identical everywhere
    ├── lessons/                  # rendered
    ├── reference/                # rendered cheat sheets
    └── cheat-sheets -> reference

<skill>/
├── SKILL.md
├── scripts/render.py             # source → lesson / cheat-sheet HTML
├── scripts/chrome.py             # shared theme, stylesheet, header, footer for any page
├── scripts/test_render.py        # self-check
├── assets/                       # style.css, quiz.js, templates/
├── template/                     # new-course.sh + skeleton/
├── examples/fomo/                # one reference lesson and cheat sheet (read-only)
└── references/                   # format documentation
```

Rules:

- Never write state or generated material into the skill folder.
- `<course>` is the short course code used by the lecture folders (`fomo`, `pmpp`, …), lowercase.
- `assets/quiz.js` and `assets/style.css` are copies, not symlinks. Change them in the skill, then
  copy to every course so the courses stay in step.
- After editing `template/header.html`, run from the site repo:
  `uv run <skill>/scripts/chrome.py $(find ws26-27 -mindepth 2 -name '*.html' -not -path '*-graph/*')`
- Lessons with a mind map load the pinned Mermaid bundle from jsDelivr (added by `render.py`); no
  Mermaid file is copied into the course.
- One deck per lesson, one cheat sheet per deck.
- A file still containing `<...>` is a template, not state: run the setup interview in `SKILL.md`
  before generating anything.

## New course

Run `template/new-course.sh <slug> "<Course Title>" "<Badge Label>" ["<lede>"]` (see
[`../template/AGENTS.md`](../template/AGENTS.md)). It creates the course folder and
`src/ws26-27/<slug>/`, copies the assets, and applies the shared chrome. It refuses to run if the
course-site repo is missing or the destination already exists. Then do the steps it prints, run the
setup interview in `SKILL.md`, and fill `MISSION.md`/`NOTES.md`/`RESOURCES.md`.

## MISSION.md

```markdown
# Mission: <course name> — <university>, <term>

## Why

<exam date, grade target, what is currently behind>

## Success looks like

- <observable ability tied to the exam or project>
- <an ability to compute or compare, not just recall>

## Constraints

- <time per week>
- <preferred study style>
- <rules that forbid certain help, e.g. individual labs>

## Out of scope

- <what the learner explicitly does not want>
```

Change it only when the goal changes, and say why in `NOTES.md`.

## NOTES.md

```markdown
# Notes (teacher's scratchpad)

## Learner preferences (<YYYY-MM-DD>)

- Goal, time budget, current position.
- Style: <lesson then questions | Socratic | both>.
- Language rule.
- Format overrides, if any.

## Lesson format defaults

- <the baseline counts and components for every lesson>

## Course plan (≈<N> min per unit)

1. <lecture number and topic> — <queued | written>

## Working notes

- <deck-specific observations>
```

Append dated entries after each lesson: what was produced, what confused the learner, what to
review next. Never rewrite an older entry.

## RESOURCES.md

```markdown
# Resources

## Primary (highest trust — the exam is built from these)

- **Course slides**, <path or URL> — cite as _deck p.N_.
- **Exercises / projects**, <path or URL>.
- **Previous year**, <path or URL> — may be revised.

## Books / chapters

- <author>, _<title>_, <chapter and topic> — <URL>

## Papers cited in slides

- <authors>, "<title>" (<venue, year>) — <URL> (<deck p.N>)

## Community

- <forum, Q&A sessions, office hours>
```

Add a source only after checking it; record the version or date checked. Lesson citations use the
`deck p.N` form for slides and a normal link for everything else.

## Switching course

Switching course means switching folder: each course keeps its own state and output under
`~/repo/minhh-nguyen.github.io/ws26-27/<course>/`. Nothing is archived or moved. Never delete a
course folder without asking.

## Output naming

- Lesson: `src/ws26-27/<course>/NNNN-<slug>.md` → `lessons/NNNN-<slug>.html`, numbered continuously within the course.
- Cheat sheet: `src/ws26-27/<course>/lNN-<slug>.md` → `cheat-sheets/lNN-<slug>.html` (physically `reference/`),
  where `NN` is the lecture number.
- Do not reuse a number after a lesson is written; if the deck splits, use the next two numbers.
