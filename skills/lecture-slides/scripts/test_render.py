#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown>=3.5"]
# ///
"""Self-check for render.py: uv run scripts/test_render.py"""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import chrome
import render

HEAD = "---\nkind: lesson\ncourse: C\nlecture: 04\ntopic: T\ndeck: L04\nlesson: 0004\ntitle: Title\n{extra}---\n\n"


def build(body: str, extra: str = ""):
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "0004-x.md"
        src.write_text(HEAD.format(extra=extra) + body, encoding="utf-8")
        page, _, r = render.render(src)
    return page, r


def fenced(kind: str, body: str) -> str:
    return f"```{kind}\n{body}\n```\n"


class Syntax(unittest.TestCase):
    def test_escaped_pipe(self):
        page, _ = build(fenced("keywords", r"kl | KL | | q(z \| x) [[p.1]]. | why \| so"))
        self.assertIn("q(z | x)", page)
        self.assertIn("why | so", page)

    def test_multiline_pre(self):
        page, _ = build(fenced("whatis", "<pre>a &lt; b;&#10;c &amp;= 1;</pre> | ok"))
        self.assertIn("<pre>a &lt; b;&#10;c &amp;= 1;</pre>", page)

    def test_levels(self):
        page, _ = build(fenced("tf", "T | [hard] S | why") + fenced("exam", "[easy] Explain why | q"))
        self.assertIn('<span class="lv hard">hard</span>S', page)
        self.assertIn('<li><span class="lv easy">easy</span><strong>Explain why.</strong> q</li>', page)

    def test_other_position_wordings_are_fixed(self):
        base = "Q: q\n- a\n- b\n- c\n{d}A: 1\nWhy: {why}"
        for why in ("Option D fails.", "options A and B differ", "answer B is wrong", "option b", "the former holds"):
            page, _ = build(fenced("mcq", base.format(d="- d\n", why=why)))
            self.assertIn("data-fixed", page, why)
        page, _ = build(fenced("mcq", "Q: q\n- a\n- b\n- All of the above\nA: 3\nWhy: w"))
        self.assertIn("data-fixed", page)
        page, _ = build(fenced("mcq", base.format(d="", why="<strong>B.</strong> is right")))
        self.assertIn("data-fixed", page)

    def test_the_word_answer_before_an_article_is_not_a_position(self):
        page, _ = build(fenced("mcq", "Q: q\n- a\n- b\n- c\nA: 1\nWhy: The answer a thread gives is stale."))
        self.assertNotIn("data-fixed", page)

    def test_mindmap_has_no_label(self):
        page, _ = build("## 1 · S\n\n" + fenced("keywords", "z | zed | | d [[p.1]]. | w"))
        self.assertIn('<div class="mm">\n<div class="mm-canvas">', page)
        self.assertNotIn("Mind map", page)

    def test_numeric_calc(self):
        page, _ = build(fenced("calc", "Q: 5/2?\nS: 2.5\nN: 2.5 | 0.1"))
        self.assertIn('class="calc-check" data-num="2.5" data-tol="0.1"', page)

    def test_code_block(self):
        page, r = build(fenced("code", "Q: <code>x</code>?\nS: y"))
        self.assertIn('<span class="qtype code">Code</span>', page)
        self.assertEqual(r.counts["code"], 1)

    def test_progress_prev_slides_footer(self):
        page, _ = build("text\n", "progress: yes\nprev: 0003-y.html\nslides: ../../s.pdf\nfooter: Bye.\n")
        self.assertIn('data-progress="lesson-0004"', page)
        self.assertIn('prev: <a href="0003-y.html">0003</a>', page)
        self.assertIn('<a href="../../s.pdf">slides</a>', page)
        self.assertIn("<footer>Bye.</footer>", page)

    def test_position_reference_is_fixed(self):
        body = "Q: q\n- a\n- b\n- c\nA: 1\nWhy: Option B computes it."
        page, _ = build(fenced("mcq", body))
        self.assertIn('data-answer="0" data-fixed', page)
        page, _ = build(fenced("mcq", body.replace("Option B computes it.", "because")))
        self.assertNotIn("data-fixed", page)

    def test_mindmap_label_is_plain_text(self):
        page, _ = build("## 1 · S\n\n" + fenced("keywords", "z | z<sup>J</sup> a&#95;b | | d [[p.1]]. | w"))
        self.assertIn("zJ a_b", page)

    def test_crumb_titles_and_page_title(self):
        page, _ = build("t\n", 'prev: 0003-y.html\nprev_title: Before\nlinks: <a href="h.html">hub</a>\npage_title: My tab\n')
        self.assertIn('prev: <a href="0003-y.html">Before</a>', page)
        self.assertIn('<a href="h.html">hub</a>', page)
        self.assertIn("<title>My tab</title>", page)

    def test_four_option_mcq(self):
        page, _ = build(fenced("mcq", "Q: q\n- a\n- b\n- c\n- d\nA: 4\nWhy: w"))
        self.assertIn('data-answer="3"', page)

    def test_bank20_counts(self):
        rows = "\n".join(f"T | [{'easy' if i < 10 else 'hard'}] s{i} | w" for i in range(19))
        page, r = build(fenced("tf", rows), "bank: 20\n")
        problems = render.check(r, "lesson", page)
        self.assertTrue(any(p.startswith("tf: 19") for p in problems), problems)
        self.assertFalse(any(p.startswith("keywords") for p in problems), problems)


CHROME = (
    '<header class="site-header"><nav><a href="/ws26-27/">All</a><a href="/ws26-27/c/">C</a>'
    "</nav></header>\n"
    '<footer class="site-footer">f</footer>\n'
)


class Chrome(unittest.TestCase):
    def apply(self, page):
        return chrome.apply_chrome(page, CHROME, "/ws26-27/c/lessons/a.html", "../assets/style.css")

    def test_idempotent(self):
        old = (
            '<!DOCTYPE html><html><head><link rel="stylesheet" href="../assets/course.css">'
            '<link rel="stylesheet" href="../assets/components.css?v=1">'
            '<script src="../assets/course.js" defer></script></head>'
            '<body><main class="wrap"><p>x</p></main><script src="../assets/bq.js"></script></body></html>'
        )
        once = self.apply(old)
        self.assertEqual(once, self.apply(once))
        self.assertEqual(once.count('class="site-header"'), 1)
        self.assertEqual(once.count('class="site-footer"'), 1)
        self.assertEqual(once.count("/assets/theme.js"), 1)
        self.assertEqual(once.count('localStorage.getItem("theme")'), 1)
        self.assertEqual(once.count("quiz.js"), 1)
        self.assertEqual(once.count("style.css"), 1)
        self.assertNotRegex(once, r"course\.(css|js)|components\.css|bq\.js")
        self.assertIn('href="/ws26-27/c/" aria-current="page"', once)

    def test_idempotent_on_indented_html(self):
        once = self.apply('<html>\n    <head>\n        <meta />\n    </head>\n    <body>\n        <main>\n        </main>\n    </body>\n</html>\n')
        self.assertEqual(once, self.apply(once))

    def test_keeps_other_files_with_similar_names(self):
        page = self.apply(
            '<head><link rel="stylesheet" href="print-style.css"><script src="pop-quiz.js"></script></head><body>x</body>'
        )
        self.assertIn("print-style.css", page)
        self.assertIn("pop-quiz.js", page)

    def test_page_without_head_or_main(self):
        once = self.apply("<h1>x</h1>")
        self.assertEqual(once, self.apply(once))
        self.assertIn('class="site-header"', once)


class OneCommand(unittest.TestCase):
    def site(self, d: str, notes: str = "") -> Path:
        site = Path(d).resolve()
        for sub in ("template", "src/ws26-27/c", "ws26-27/c/lessons"):
            (site / sub).mkdir(parents=True)
        (site / "template" / "header.html").write_text(CHROME, encoding="utf-8")
        (site / "ws26-27" / "c" / "NOTES.md").write_text(notes, encoding="utf-8")
        (site / "ws26-27" / "c" / "index.html").write_text(
            "<h1>C</h1>\n<table>\n<tr><th>#</th><th>Lecture</th><th>Lesson</th><th>Cheat sheet</th><th>Core skill</th></tr>\n"
            '<tr><td>01</td><td>A</td><td><a href="lessons/0001-a.html">0001</a></td><td></td><td>x</td></tr>\n</table>\n',
            encoding="utf-8",
        )
        (site / "src" / "ws26-27" / "c" / "0001-a.md").write_text("---\ncourse: Cee\n---\n", encoding="utf-8")
        return site

    def test_new_writes_both_sources_with_front_matter(self):
        with tempfile.TemporaryDirectory() as d:
            site = self.site(d, "uses bank: 20")
            lesson, cheat = render.scaffold(site, "c", "2", "storage", "Disks & SSDs")
            self.assertEqual((lesson.name, cheat.name), ("0002-storage.md", "l02-storage.md"))
            text = lesson.read_text(encoding="utf-8")
            for line in ("course: Cee", "lecture: 02", "topic: Disks & SSDs", "lesson: 0002", "cheat: l02-storage.html", "bank: 20"):
                self.assertIn(line + "\n", text)
            self.assertIn("lesson_file: 0002-storage.html\n", cheat.read_text(encoding="utf-8"))
            with self.assertRaises(render.SourceError):
                render.scaffold(site, "c", "2", "storage", "again")

    def test_build_renders_lesson_cheat_and_index_row_once(self):
        with tempfile.TemporaryDirectory() as d:
            site = self.site(d)
            lesson, _ = render.scaffold(site, "c", "2", "storage", "Disks")
            for _ in range(2):
                self.assertEqual(render.build(lesson), 0)
            course = site / "ws26-27" / "c"
            self.assertTrue((course / "lessons" / "0002-storage.html").is_file())
            self.assertTrue((course / "cheat-sheets" / "l02-storage.html").is_file())
            self.assertTrue((course / "assets" / "style.css").is_file())
            index = (course / "index.html").read_text(encoding="utf-8")
            self.assertEqual(index.count('href="lessons/0002-storage.html"'), 1)
            self.assertIn('<td>02</td><td>Disks</td><td><a href="lessons/0002-storage.html">0002</a></td>', index)
            self.assertIn('<a href="cheat-sheets/l02-storage.html">L02</a>', index)

    def test_course_without_html_index_says_what_to_do(self):
        with tempfile.TemporaryDirectory() as d:
            site = self.site(d)
            (site / "ws26-27" / "c" / "index.html").unlink()
            lesson, _ = render.scaffold(site, "c", "2", "storage", "Disks")
            with contextlib.redirect_stderr(io.StringIO()) as err:
                render.build(lesson)
        self.assertIn("add the link by hand", err.getvalue())

    def test_unknown_course_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(render.SourceError):
                render.scaffold(self.site(d), "nope", "1", "x", "X")


class MindMap(unittest.TestCase):
    def test_converts_a_list_mind_map(self):
        old = (
            '<body><div class="mm"><strong> </strong><ul><li>Root<ul><li>1 · One<ul><li><a href="#a">leaf &amp; co</a></li>'
            "</ul></li><li>2 · Two</li></ul></li></ul></div>\n<h2>x</h2></body>"
        )
        new = chrome.add_mindmap(old)
        self.assertIn('<pre class="mermaid">', new)
        for label in ("root[&quot;Root", "1 · One", "leaf &amp; co", "2 · Two"):
            self.assertIn(label, new)
        self.assertNotIn("<ul>", new)
        self.assertEqual(new.count('class="mm"'), 1)
        self.assertEqual(new.count("mermaid.min.js"), 1)
        self.assertEqual(new, chrome.add_mindmap(new))

    def test_builds_one_from_headings(self):
        new = chrome.add_mindmap("<body><h1>T</h1>\n<p>i</p>\n<h2>A</h2><h3>a1</h3><h2>B <span class=\"cite\">p.1</span></h2></body>")
        self.assertLess(new.index('class="mm"'), new.index("<h2>"))
        self.assertIn("a1", new)
        self.assertNotIn("p.1&quot;", new)

    def test_page_with_one_section_is_left_alone(self):
        page = "<body><h1>T</h1><h2>A</h2></body>"
        self.assertEqual(chrome.add_mindmap(page), page)


class Tree(unittest.TestCase):
    def test_output_path_from_src_tree(self):
        with tempfile.TemporaryDirectory() as d:
            site = Path(d).resolve()
            (site / "template").mkdir()
            (site / "template" / "header.html").write_text(CHROME, encoding="utf-8")
            src = site / "src" / "ws26-27" / "c" / "0004-x.md"
            src.parent.mkdir(parents=True)
            src.write_text(HEAD.format(extra="") + "t\n", encoding="utf-8")
            page, out, _ = render.render(src)
            self.assertEqual(out, site / "ws26-27" / "c" / "lessons" / "0004-x.html")
            self.assertIn('href="../assets/style.css"', page)
            self.assertIn('class="site-header"', page)
            index = src.with_name("index.md")
            index.write_text("---\nkind: cheat\ncourse: C\nlecture: 0\ntopic: T\ntitle: Home\n---\nt\n", encoding="utf-8")
            page, out, _ = render.render(index)
            self.assertEqual(out, site / "ws26-27" / "c" / "index.html")
            self.assertIn('href="assets/style.css"', page)

    def test_nested_course_home_and_assets_override(self):
        with tempfile.TemporaryDirectory() as d:
            site = Path(d).resolve()
            (site / "template").mkdir()
            (site / "template" / "header.html").write_text(CHROME, encoding="utf-8")
            (site / "ws26-27" / "c").mkdir(parents=True)
            (site / "ws26-27" / "c" / "index.html").write_text("x", encoding="utf-8")
            src = site / "src" / "ws26-27" / "c" / "sub" / "0004-x.md"
            src.parent.mkdir(parents=True)
            src.write_text(HEAD.format(extra="assets: ../assets\n") + "t\n", encoding="utf-8")
            page, _, _ = render.render(src)
            self.assertIn('<a href="../../index.html">C</a>', page)
            self.assertIn('href="../../assets/style.css"', page)

    def test_out_override_keeps_course_assets(self):
        with tempfile.TemporaryDirectory() as d:
            site = Path(d).resolve()
            (site / "template").mkdir()
            (site / "template" / "header.html").write_text(CHROME, encoding="utf-8")
            src = site / "src" / "ws26-27" / "c" / "index.md"
            src.parent.mkdir(parents=True)
            src.write_text(
                "---\nkind: cheat\ncourse: C\nlecture: 0\ntopic: T\ntitle: Home\nout: lessons/index.html\n---\nt\n",
                encoding="utf-8",
            )
            page, out, _ = render.render(src)
            self.assertEqual(out, site / "ws26-27" / "c" / "lessons" / "index.html")
            self.assertIn('href="../assets/style.css"', page)

    def test_index_page_is_just_the_name_and_the_body(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "index.md"
            src.write_text(
                "---\nkind: cheat\ncourse: C\nlecture: 0\ntopic: T\ntitle: Course Name\n---\n## List\n", encoding="utf-8"
            )
            page, _, _ = render.render(src)
        self.assertIn("<h1>Course Name</h1>", page)
        self.assertIn("<title>Course Name</title>", page)
        for absent in ('class="crumbs"', 'class="subtitle"', "Lecture 0"):
            self.assertNotIn(absent, page)

    def test_chrome_file_reuses_existing_stylesheet(self):
        with tempfile.TemporaryDirectory() as d:
            site = Path(d).resolve()
            for sub in ("template", "c/a/assets", "c/ex"):
                (site / sub).mkdir(parents=True)
            (site / "template" / "header.html").write_text(CHROME, encoding="utf-8")
            (site / "c" / "a" / "assets" / "style.css").write_text("", encoding="utf-8")
            page = site / "c" / "ex" / "p.html"
            page.write_text("<head></head><body>x</body>", encoding="utf-8")
            chrome.chrome_file(page, site / "c" / "a" / "assets")
            first = page.read_text(encoding="utf-8")
            self.assertIn('href="../a/assets/style.css"', first)
            chrome.chrome_file(page)
            self.assertEqual(first, page.read_text(encoding="utf-8"))

    def test_skeletons_render(self):
        templates = Path(__file__).parent.parent / "assets" / "templates"
        for name in ("lesson.md", "cheat.md"):
            _, _, r = render.render(templates / name)


if __name__ == "__main__":
    unittest.main()
