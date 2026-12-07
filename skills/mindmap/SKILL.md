---
name: mindmap
description: "[role: util.mindmap] Render a mind map as a PNG image from a short Markdown outline with one script call, and place it in Notion or a document. Mode: do. Use when the user asks to draw a mind map / sơ đồ tư duy / mindmap for a lecture, topic or page, especially for Notion, where Mermaid shows raw code. Do NOT use for the mind maps inside lecture-slides HTML lessons ([role: study.lecture] generates those itself), for data charts ([role: research.figures]), or for flowcharts and architecture diagrams."
---

# Mind map

Mode: **do**. One outline file in, one PNG out. Cheap by design: write the outline, run one
command, look at the image once, place it.

## Workflow

1. **Read the source first.** For a lecture, read the user's Markdown version of the deck and
   cover the whole deck: one branch per part of the lecture.
   Write only what the slides say.
2. **Write the outline** to the scratchpad (never into this skill folder), in this format:

   ```markdown
   # Root title

   ## Branch

   - short leaf
   - short leaf
   ```

   Three levels only. 5–9 branches, 3–6 leaves each, leaves under ~45 characters (shorthand
   like `·`, `→`, `×`, `≈` is fine). Example: [examples/l1-storage.md](examples/l1-storage.md).

3. **Render:**

   ```bash
   uv run --with playwright python ~/.claude/skills/mindmap/scripts/mindmap.py <outline.md> -o <out.png>
   ```

   It balances branches left and right of the root, wraps long text, and draws the connectors.
   It uses the system Google Chrome; if Chrome is missing, run
   `uv run --with playwright playwright install chromium` once. `--html` also saves the page.

4. **Look at the PNG once** (Read it). Fix the outline, not the script, if a label is wrong.
5. **Place it** (below).

## Placing it in Notion

1. `notion-create-file-upload` with `filename: "<slug>-mindmap.png"`.
2. Send the file with the returned URL and headers:

   ```bash
   curl -sS -X POST "<upload_url>" -H "authorization: <value from upload_headers>" \
     -F "file=@<out.png>;filename=<slug>-mindmap.png;type=image/png"
   ```

3. `notion-update-page`: `insert_content` at `{"type":"start"}` with
   `<image source="file-upload://<file_upload_id>" />` followed by `---`, or `update_content` to
   replace an old Mermaid block or image with that line.
4. Re-fetch the page once and check that the top block is an `<image …>`.

## Hard rules

- Never write slide or page numbers (`p.6-17`) in a map: not in the root, branches or leaves.
- Never put a Mermaid code block in Notion as the mind map: it shows raw code and wide maps are
  unreadable. Always the PNG.
- Never write `$` in Notion text around the image (Notion reads `$…$` as math).
- Outline and PNG are scratch files: keep them in the session scratchpad, not in the skill
  folder or the user's project, unless the user asks to keep them somewhere.
- Do not edit `scripts/mindmap.py` for one map. Change it only for a bug or a layout change the
  user asked for, and re-run the example to check.

## Handover

| Request                                                         | Skill                      |
| --------------------------------------------------------------- | -------------------------- |
| Mind map image for Notion, a doc, or chat                       | this skill                 |
| A full HTML lesson or lecture page (its mind map comes with it) | `[role: study.lecture]`    |
| A chart from data (CSV, numbers)                                | `[role: research.figures]` |
