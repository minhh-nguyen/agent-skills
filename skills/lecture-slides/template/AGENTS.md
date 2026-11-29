# template/

A scaffold for new `ws26-27/<course>/` sites, so every new course starts out
identical to the existing four (HCSD, PMPP, FOMO, Chinese I & II) instead of
each being designed from scratch by a different agent/chat.

This is the `render.py`-aware copy of the course-site repo's `template/`: `new-course.sh` here also
creates `src/ws26-27/<slug>/`, copies `assets/style.css` + `assets/quiz.js` from the skill, adds the
`cheat-sheets` alias, and resolves the site repo (`~/repo/minhh-nguyen.github.io`) by absolute path.

## What's here

- `skeleton/` — one course's starting files: `index.html` (with `{{COURSE_TITLE}}`,
  `{{COURSE_LABEL}}`, `{{COURSE_SLUG}}`, `{{COURSE_LEDE}}` placeholders), the shared `assets/style.css` and `assets/quiz.js`,
  `MISSION.md`/`NOTES.md`/`RESOURCES.md`, and empty `lessons/`/`reference/` folders.
- `new-course.sh` — copies `skeleton/` into `ws26-27/<slug>/` and fills in the
  placeholders.

## Using it (for an agent setting up a new course)

```
template/new-course.sh <slug> "<Course Title>" "<Badge Label>" ["<one-line lede>"]
```

The header and footer of every course page come from `<site>/template/header.html`, applied by the
lecture-slides skill's `scripts/chrome.py` (and by `render.py` for rendered pages). To add a course
to the navigation, add one link there and run the command the script prints. The home page, blog and
the `ws26-27/` hub keep their own markup and are edited by hand.

Do not hand-write a new course's `index.html` or CSS, and do not copy an existing course folder:
always start from `template/skeleton/`.

## Keeping the template in sync

`skeleton/assets/` (where present) holds copies of the skill's `style.css` and `quiz.js`. Change them
in the skill first, then copy them to the skeleton and every course.
