#!/usr/bin/env python3
"""Build the LIL-branded learning materials from the course content, so they always match the lessons.

For every course:  book (PDF for print, EPUB for phones) and a project kit (zip: workbook, tracker, portfolio, programs)
For every path:    a path guide (PDF)
With --tutor:      a tutor guide per course (PDF, with marking guidance; not published)

Usage: python3 tools/build_books.py --out DIR [--course ID ...] [--path ID ...] [--tutor] [--edition 2026-12-26]
Needs: pip install -r tools/requirements-books.txt, and Pango (apt: libpango-1.0-0 libpangoft2-1.0-0).
"""
import argparse
import datetime
import hashlib
import html
import io
import json
import re
import sys
import uuid
import zipfile
from pathlib import Path

import yaml
from markdown_it import MarkdownIt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from course_layout import body, front_matter, week_dirs  # noqa: E402
from test_labs import lesson_files  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
E = html.escape
MD = MarkdownIt("commonmark", {"html": False, "xhtmlOut": True}).enable("table")


def _fence(self, tokens, idx, options, env):
    """One box for each program or terminal. Every line is its own block, so a line that is too long for the paper goes on
    indented and nobody takes it for two. In a terminal, what the learner types is coloured."""
    t = tokens[idx]
    term = t.info.startswith("console")
    out = "".join('<span class="t">' + E(x) + "</span>" if term and x.startswith(("$ ", "> ")) else "<span>" + E(x) + "</span>"
                  for x in t.content.splitlines())
    return ('<pre class="term">' if term else "<pre>") + f"<code>{out}</code></pre>\n"


MD.add_render_rule("fence", _fence)
SITE = "https://legasinstitute.com"
STAMP = (2026, 1, 1, 0, 0, 0)       # fixed file times, so the same content always gives the same zip


def _y(p):
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.is_file() else {}


def _en(x):
    return (x.get("en") or "") if isinstance(x, dict) else (x or "")


def rubric_of(task, lab):
    r = task.get("rubric")
    r = r.get("en") if isinstance(r, dict) else r
    if r:
        return [x if isinstance(x, str) else _en(x.get("criterion", x)) for x in r]
    return [_en(x.get("criterion")) for x in lab.get("rubric") or []]


def load(cid):
    d = CONTENT / cid
    c = _y(d / "course.yaml")
    weeks = []
    for w in week_dirs(d):
        wy = _y(w / "week.yaml")
        ms = []
        for mid in wy.get("missions", []):
            m = w / mid
            md = (m / "en.md").read_text(encoding="utf-8")
            fm = front_matter(md)
            ms.append({"id": f"{w.name}-{mid}", "url": f"{cid}/{w.name}-{mid}.html", "mid": mid, "dir": m, "title": fm.get("title") or mid, "minutes": fm.get("minutes") or 0,
                       "outcomes": fm.get("outcomes") or [], "signoff": fm.get("signoff") or {}, "md": re.sub(r"(?m)^(\*\*From:\*\*.*?)[ ]*\n(?=\*\*Subject:)", r"\1  \n", body(md)), "task": _y(m / "task.yaml"),
                       "lab": _y(m / "lab.yaml"), "refs": _y(m / "sources.yaml").get("references") or [], "quiz": _y(m / "check.yaml").get("questions") or []})
        weeks.append({"id": w.name, "title": _en(wy.get("title")) or w.name, "missions": ms})
    return {"id": cid, "title": _en(c.get("title")), "story": _en(c.get("story")), "welcome": _en(c.get("welcome")) or _en(c.get("story")),
            "outcomes": (c.get("outcomes") or {}).get("en", []), "award": _en(c.get("award")), "roles": c.get("nice_work_roles") or [],
            "weeks_n": str(c.get("weeks", "")).split()[0], "weeks": weeks}


def lessons(c):
    return [m for w in c["weeks"] for m in w["missions"]]


def projects(c):
    return [(w, m) for w in c["weeks"] for m in w["missions"] if m["task"]]


def reviewed(ms):
    names = {m["signoff"].get("expert") for m in ms}
    if "pending" in names or None in names:
        return "This edition is waiting for expert review. Some lessons may still change."
    return f"Reviewed by {' and '.join(sorted(names))}, subject expert."


def ticks(items):
    return '<ul class="tick">' + "".join(f"<li>{E(str(i))}</li>" for i in items) + "</ul>"


def ul(items):
    return "<ul>" + "".join(f"<li>{E(str(i))}</li>" for i in items) + "</ul>"


def cover(kind, title, line, foot, book):
    logo = (ROOT / "identity" / "brand" / "logo.svg").as_uri()
    return (f'<section class="cover" data-book="{E(book)}"><img src="{logo}" alt=""/><div class="inst">Legas Institute<br/>of Learning</div>'
            f'<div class="kind">{E(kind)}</div><div class="title">{E(title)}</div><div class="line">{E(line)}</div>'
            f'<div class="band"></div><div class="foot">{E(foot)}</div></section>')


def imprint(kind, title, edition, note):
    return f"""<section class="front"><h2>About this {kind}</h2>
<p><strong>{E(title)}</strong><br/>Legas Institute of Learning (LIL)<br/>Edition of {edition}</p>
<p>{E(note)}</p>
<p>The newest edition is always free at <a href="{SITE}/library.html">legasinstitute.com/library.html</a>. If someone charged you for this {kind}, they had no reason to.</p>
<p>The text is licensed under Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0). You may copy, print, translate and adapt it, if you name Legas Institute of Learning and share your version under the same licence. The LIL name, monogram and certificate designs are not included in that licence.</p>
<p>KFL Group and the people in the stories are invented. Any likeness to a real company or person is accidental.</p>
<p>Found a mistake? Write to <a href="mailto:legasinstitute@gmail.com">legasinstitute@gmail.com</a> with the page number.</p></section>"""


def lesson_html(m, for_epub=False):
    h = f'<h1>{E(m["title"])}</h1><p class="meta">About {m["minutes"]} minutes</p>'
    if m["outcomes"]:
        h += f'<div class="outcomes"><h2>You will be able to</h2>{ul(m["outcomes"])}</div>'
    h += MD.render(re.sub(r"(?m)^(\*\*Interactive:\*\* .+)$", rf"\1 Open it at [legasinstitute.com/explainers/{m['url']}](https://legasinstitute.com/explainers/{m['url']}).", m["md"]))
    t = m["task"]
    if t:
        h += (f'<div class="handin"><h2>Hand in</h2><p>{E(_en(t.get("deliverable")).strip())}</p>'
              f'<p><strong>It is ready when:</strong></p>{ticks(rubric_of(t, m["lab"]))}</div>')
        h += "<h2>Questions about your own work</h2><ol>" + "".join(f"<li>{E(_en(q.get('prompt')))}</li>" for q in t.get("questions") or []) + "</ol>"
    if m["refs"]:
        h += '<h2>References</h2><ul class="refs">' + "".join(
            f'<li><a href="{E(str(r.get("url", "")))}">{E(str(r.get("title", "")))}</a>{": " + E(str(r["note"])) if r.get("note") else ""}</li>' for r in m["refs"]) + "</ul>"
    return h


HOW = """<section class="front"><h2>How to use this book</h2>
<p>This book is written for you, the learner. It holds the whole course: every explanation, command, program, practice and answer. You can study with this book alone, with no tutor and no connection. If your course has a tutor, he or she teaches from the same book.</p>
<ol><li>Read the ticket. It is the problem that somebody at KFL needs solved.</li><li>Read the concept slowly, then follow the worked example.</li>
<li>Do the lab on your own machine and type everything yourself. Reading alone will not teach you this work.</li><li>Do each practice round before you look at the answers. Repeat a round the next day if you needed them.</li><li>Compare your result with the list under Hand in, and submit it on the platform.</li>
<li>Keep every project in your portfolio. The project kit for this course has the folders and templates.</li></ol>
<p>Quizzes, task codes, tutor feedback and your certificate are on the platform: <a href="https://my.legasinstitute.com">my.legasinstitute.com</a>.</p></section>"""


def render(parts, title):
    from weasyprint import HTML
    css = (ROOT / "site" / "book" / "book.css").read_text(encoding="utf-8")
    pf, bf = (ROOT / "portal" / "students" / "fonts").as_uri(), (ROOT / "site" / "book" / "fonts").as_uri()
    css = re.sub(r"url\(fonts/([^)]+)\)", lambda m: f"url({pf if m[1].endswith('.ttf') else bf}/{m[1]})", css)
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/><title>{E(title)}</title><meta name="author" content="Legas Institute of Learning"/>'
           f"<style>{css}</style></head><body>{''.join(parts)}</body></html>")
    return HTML(string=doc).write_pdf()


def toc(c):
    out = '<section class="front"><h2>Contents</h2><ul class="toc">'
    for w in c["weeks"]:
        out += f'<li class="w"><a href="#{w["id"]}">{E(w["title"])}</a></li>'
        out += "".join(f'<li class="l"><a href="#{m["id"]}">{E(m["title"])}</a></li>' for m in w["missions"])
    return out + "</ul></section>"


def course_book(c, edition):
    title = f"{c['title']}: course book"
    parts = [cover("Course book", c["title"], c["outcomes"][0] if c["outcomes"] else "", c.get("sample") or f"{c['weeks_n']} weeks, {len(lessons(c))} lessons, {len(projects(c))} projects. Free to use, copy and share.", title),
             imprint("book", c["title"], edition, reviewed(lessons(c))), toc(c),
             f'<section class="front"><h2>Welcome</h2>{MD.render(c["welcome"])}<h2>What you will be able to do</h2>{ul(c["outcomes"])}<p><strong>Award:</strong> {E(c["award"])}</p></section>', HOW]
    for w in c["weeks"]:
        parts.append(f'<section class="week" id="{w["id"]}"><h1>{E(w["title"])}</h1>{ul(m["title"] for m in w["missions"])}</section>')
        parts += [f'<section class="lesson" id="{m["id"]}">{lesson_html(m)}</section>' for m in w["missions"]]
    return render(parts, title)


def zip_add(z, name, data):
    i = zipfile.ZipInfo(name, STAMP)
    i.compress_type = zipfile.ZIP_DEFLATED
    i.external_attr = 0o644 << 16
    z.writestr(i, data)


def course_epub(c, edition):
    """A small, plain EPUB 3 that phone readers can open offline."""
    uid = uuid.uuid5(uuid.NAMESPACE_URL, f"{SITE}/courses/{c['id']}")
    page = lambda t, h: f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en"><head><title>{E(t)}</title><link rel="stylesheet" type="text/css" href="s.css"/></head><body>{h}</body></html>'
    intro = (f'<h1>{E(c["title"])}</h1><p>Legas Institute of Learning, edition of {edition}</p>{MD.render(c["welcome"])}<h2>What you will be able to do</h2>{ul(c["outcomes"])}'
             + imprint("book", c["title"], edition, reviewed(lessons(c))) + HOW)
    files = [("intro", "Welcome", page("Welcome", intro))]
    nav = '<li><a href="intro.xhtml">Welcome</a></li>'
    for w in c["weeks"]:
        nav += f'<li><span>{E(w["title"])}</span><ol>' + "".join(f'<li><a href="{m["id"]}.xhtml">{E(m["title"])}</a></li>' for m in w["missions"]) + "</ol></li>"
        files += [(m["id"], m["title"], page(m["title"], lesson_html(m, True))) for m in w["missions"]]
    css = ("body{font-family:sans-serif;line-height:1.5}h1,h2,h3{font-family:serif;color:#0A504C}pre span{display:block;padding-left:1.5em;text-indent:-1.5em}.t{color:#0A504C;font-weight:bold}pre{white-space:pre-wrap;background:#F3EADB;padding:.6em;font-size:.8em}"
           "table{border-collapse:collapse}td,th{border:1px solid #E8DCC6;padding:.3em}.handin{border:1px solid #E8735A;padding:.8em}")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype", STAMP), "application/epub+zip")
        zip_add(z, "META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="O/c.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        zip_add(z, "O/s.css", css)
        zip_add(z, "O/nav.xhtml", page("Contents", f'<nav epub:type="toc"><h1>Contents</h1><ol>{nav}</ol></nav>'))
        for n, _, h in files:
            zip_add(z, f"O/{n}.xhtml", h)
        man = "".join(f'<item id="x{i}" href="{n}.xhtml" media-type="application/xhtml+xml"/>' for i, (n, _, _) in enumerate(files))
        spine = "".join(f'<itemref idref="x{i}"/>' for i in range(len(files)))
        zip_add(z, "O/c.opf", f'<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="u"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="u">urn:uuid:{uid}</dc:identifier><dc:title>{E(c["title"])}: LIL course book</dc:title><dc:language>en</dc:language><dc:creator>Legas Institute of Learning</dc:creator><dc:rights>CC BY-SA 4.0</dc:rights><meta property="dcterms:modified">{edition}T00:00:00Z</meta></metadata><manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="css" href="s.css" media-type="text/css"/>{man}</manifest><spine>{spine}</spine></package>')
    return buf.getvalue()


def workbook(c, edition):
    """An editable Word workbook: one page per project with the brief, a checklist and space for the learner's answers."""
    from docx import Document
    from docx.shared import Pt, RGBColor
    d = Document()
    d.core_properties.author, d.core_properties.title = "Legas Institute of Learning", f"{c['title']}: project workbook"
    d.core_properties.created = d.core_properties.modified = datetime.datetime.fromisoformat(edition)
    d.styles["Normal"].font.name, d.styles["Normal"].font.size = "Atkinson Hyperlegible", Pt(11)
    for s in ("Title", "Heading 1", "Heading 2"):
        d.styles[s].font.name, d.styles[s].font.color.rgb = "Fraunces", RGBColor(0x0A, 0x50, 0x4C)
    d.add_heading(f"{c['title']}: project workbook", 0)
    d.add_paragraph("Legas Institute of Learning. Fill in one section for each project and keep it with your portfolio.")
    for label in ("Name", "Start date", "My goal for this course"):
        d.add_paragraph(f"{label}: ")
    for w, m in projects(c):
        t = m["task"]
        d.add_page_break()
        d.add_heading(m["title"], 1)
        d.add_paragraph(w["title"])
        d.add_heading("The brief", 2)
        d.add_paragraph(_en(t.get("brief")).strip())
        d.add_heading("Hand in", 2)
        d.add_paragraph(_en(t.get("deliverable")).strip())
        d.add_heading("Check before you submit", 2)
        for r in rubric_of(t, m["lab"]):
            d.add_paragraph(f"\u2610 {r}")
        d.add_heading("Questions about your own work", 2)
        for q in t.get("questions") or []:
            d.add_paragraph(_en(q.get("prompt")), style="List Number")
            d.add_paragraph("\n\n")
        d.add_heading("What I would do differently", 2)
        d.add_paragraph("\n")
    b = io.BytesIO()
    d.save(b)
    return b.getvalue()


def tracker(c, edition):
    from openpyxl import Workbook
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    s = wb.active
    s.title = "Progress"
    when = datetime.datetime.fromisoformat(edition)
    wb.properties.creator, wb.properties.created, wb.properties.modified = "Legas Institute of Learning", when, when
    s["A1"] = f"{c['title']}: progress tracker"
    s["A1"].font = Font(name="Fraunces", size=16, bold=True, color="0A504C")
    ls = [(w, m) for w in c["weeks"] for m in w["missions"]]
    first, last = 6, 5 + len(ls)
    s["A3"], s["B3"] = "Lessons done", f'=COUNTIF(E{first}:E{last},"Done")&" of {len(ls)}"'
    s["C3"], s["D3"] = "Hours left", f'=ROUND(SUMIFS(C{first}:C{last},E{first}:E{last},"<>Done")/60,1)'
    for i, h in enumerate(("Week", "Lesson", "Minutes", "Project", "Status", "Date done", "Portfolio link", "Notes"), 1):
        x = s.cell(5, i, h)
        x.font, x.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="0E6B66")
    for r, (w, m) in enumerate(ls, first):
        for i, v in enumerate((w["title"], m["title"], m["minutes"], "Yes" if m["task"] else "", "To do"), 1):
            s.cell(r, i, v).alignment = Alignment(wrap_text=True, vertical="top")
    dv = DataValidation(type="list", formula1='"To do,Doing,Submitted,Done"')
    s.add_data_validation(dv)
    dv.add(f"E{first}:E{last}")
    s.conditional_formatting.add(f"E{first}:E{last}", CellIsRule(operator="equal", formula=['"Done"'], fill=PatternFill("solid", bgColor="D7ECE8")))
    for col, n in zip("ABCDEFGH", (34, 52, 10, 10, 12, 14, 34, 34)):
        s.column_dimensions[col].width = n
    s.freeze_panes = "C6"
    b = io.BytesIO()
    wb.save(b)
    return b.getvalue()


def normal_zip(data):
    """Office files are zips with the current time inside; write them again with a fixed time."""
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as a, zipfile.ZipFile(out, "w") as z:
        for n in a.namelist():
            zip_add(z, n, a.read(n))
    return out.getvalue()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def project_kit(c, edition):
    top = f"LIL {c['title'].replace('/', ' and ')} project kit".replace(":", "")
    files, errors = lesson_files(CONTENT / c["id"])
    if errors:
        sys.exit("\n".join(errors))
    ps = projects(c)
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        put = lambda n, d: zip_add(z, f"{top}/{n}", d)
        put("READ ME FIRST.md", f"# {c['title']}: project kit\n\nLegas Institute of Learning, edition of {edition}. Newest edition: {SITE}/library.html\n\n"
            "| Item | Use |\n|---|---|\n| `Project workbook.docx` | briefs, checklists and space for your answers |\n| `Progress tracker.xlsx` | every lesson, with hours left |\n"
            "| `portfolio/` | copy this folder into your own Git repository; one folder per project |\n"
            + ("| `programs/` | every program printed in the lessons, ready to run |\n" if files else "")
            + f"\nSet up your computer first: {SITE}/setup.html, then run `lil-check setup-check {c['id']}`.\n\nNever put passwords, keys or other people's personal data in your portfolio.\n")
        put("Project workbook.docx", normal_zip(workbook(c, edition)))
        put("Progress tracker.xlsx", normal_zip(tracker(c, edition)))
        rows = ""
        for i, (w, m) in enumerate(ps, 1):
            folder, t = f"{i:02d}-{slug(m['title'])}", m["task"]
            rows += f"| {i} | [{m['title']}]({folder}/) | |\n"
            put(f"portfolio/{folder}/README.md", f"# {m['title']}\n\n**The problem.** {_en(t.get('brief')).strip()}\n\n## What I built\n\n(Two or three sentences and one picture.)\n\n## How to run it\n\n```text\n\n```\n\n"
                f"## Evidence\n\n(Output, screenshots, measurements.)\n\n## Decisions\n\n| Decision | Option I rejected | Why |\n|---|---|---|\n| | | |\n\n## Known limits\n\n\n## Checklist\n\n"
                + "".join(f"- [ ] {r}\n" for r in rubric_of(t, m["lab"])))
        put("portfolio/README.md", f"# My {c['title']} portfolio\n\n(Your name, one line about you, and how to reach you.)\n\nThree projects to look at first: \n\n| | Project | Result in one line |\n|---|---|---|\n{rows}\n"
            f"Built during the {c['title']} course at Legas Institute of Learning.\n")
        for n, (text, _) in files.items():
            put(f"programs/{n}", text)
        for m in lessons(c):
            for f in sorted((m["dir"] / "files").glob("*")) if (m["dir"] / "files").is_dir() else []:
                if f.is_file() and "key" not in f.stem and not f.name.endswith((".yaml", ".yml")):
                    put(f"files/{m['id']}/{f.name}", f.read_bytes())
    return b.getvalue()


def path_guide(p, by, edition):
    ids = list(p.get("courses") or [])
    cs = [by(i) for i in ids]
    hours = round(sum(m["minutes"] for c in cs for m in lessons(c)) / 60)
    weeks = sum(int(c["weeks_n"]) for c in cs)
    n = sum(len(projects(c)) for c in cs)
    from build_setup_missions import MANIFEST, TOOLS
    title = f"{p['title']}: path guide"
    parts = [cover("Path guide", p["title"], p["summary"], f"{weeks} weeks, about {hours} hours, {n} projects. Free.", title),
             imprint("guide", title, edition, "This guide describes the path as it is on the date above.")]
    before = {"none": "Nothing. This is where everybody starts.", "foundations": "Finish the Digital Foundations path first.", "core": "Finish the Digital Foundations path first. This path then begins with Computing Core."}[p["entry"]]
    parts.append(f'<section class="front"><h2>The path in one page</h2><p>{E(p["summary"])}</p><table><tr><th>School</th><td>{E(p["school"])}</td></tr><tr><th>Before you start</th><td>{E(before)}</td></tr>'
                 f'<tr><th>Courses</th><td>{E(", then ".join(c["title"] for c in cs))}</td></tr><tr><th>Length</th><td>{weeks} weeks at about {max(1, round(hours / max(1, weeks)))} hours a week. You set the pace.</td></tr>'
                 f'<tr><th>Final project</th><td>{E(p.get("capstone", ""))}</td></tr><tr><th>Awards</th><td>{E("; ".join(c["award"] for c in cs))}</td></tr></table>'
                 '<h2>How you are assessed</h2><p>You are judged on work, not memory. Each project has a published list of what it must show. You hand in your evidence, answer questions about your own work, and get feedback. You can improve and submit again.</p>'
                 '<h2>What this path does not promise</h2><p>A LIL certificate shows what you did at LIL. It is not a degree or a diploma, and it does not guarantee a job. Your portfolio is what employers will look at, so give it your best hours.</p></section>')
    parts.append('<section class="front"><h2>A week that works</h2><table><tr><th>Day</th><th>Do</th></tr><tr><td>1</td><td>Read the ticket and the concept. Follow the worked example.</td></tr><tr><td>2 and 3</td><td>Do the lab. Write down every error and how you solved it.</td></tr>'
                 '<tr><td>4</td><td>Finish the project and check it against the list.</td></tr><tr><td>5</td><td>Write the README, submit, and read one other learner\'s work.</td></tr></table>'
                 '<h2>When you are stuck</h2><ol><li>Read the error message aloud, slowly.</li><li>Make the problem smaller until it works, then add one thing at a time.</li><li>After 30 minutes, ask in the course help area. Say what you tried and paste the exact message.</li></ol></section>')
    for c in cs:
        tools = [TOOLS[t] for t in MANIFEST["courses"].get(c["id"], {}).get("before_week_1", [])]
        h = f'<section class="lesson"><h1>{E(c["title"])}</h1>{MD.render(c["story"])}<h2>What you will be able to do</h2>{ul(c["outcomes"])}'
        if tools:
            h += f'<h2>Install before week 1</h2>{ul(t["name"] + ": " + t["purpose"] for t in tools)}<p>Exact commands: <a href="{SITE}/setup.html">legasinstitute.com/setup.html</a></p>'
        h += "<h2>Plan and portfolio checklist</h2><table><thead><tr><th>Part</th><th>Lessons and projects</th></tr></thead><tbody>"
        for w in c["weeks"]:
            h += f'<tr><td>{E(w["title"])}</td><td>{ticks(m["title"] for m in w["missions"])}</td></tr>'
        h += "</tbody></table>"
        if c["roles"]:
            h += f'<h2>Work this points towards</h2>{ul(c["roles"])}'
        parts.append(h + "</section>")
    return render(parts, title)


def tutor_guide(c, edition):
    title = f"{c['title']}: tutor guide"
    parts = [cover("Tutor guide", c["title"], "For LIL tutors. Contains marking guidance: do not give it to learners.", f"{len(projects(c))} projects to review", title),
             f'<section class="front"><h2>Before you teach this course</h2><p>Edition of {edition}. Do each lab yourself on a clean machine before the week begins.</p>'
             '<h2>How to mark</h2><ol><li>Open the evidence before the write-up. Does it show what is claimed?</li><li>Go through the list for the project. Each line is met, partly met or not met.</li>'
             '<li>Read the answers to the questions. They are about the learner\'s own work, so a general answer copied from elsewhere does not pass.</li><li>Write feedback: one thing done well, the most important thing to fix, and how.</li>'
             '<li>If a line is not met, return it for another try. There is no limit on attempts.</li></ol><p>Reply within the time LIL has promised learners. If you cannot, tell the academic lead early.</p>'
             '<h2>One hour live, each week</h2><table><tr><th>Minutes</th><th>Do</th></tr><tr><td>0 to 5</td><td>Read the week\'s ticket together. What does the person really need?</td></tr><tr><td>5 to 20</td><td>Work one example live, including a mistake and how you find it.</td></tr>'
             '<tr><td>20 to 45</td><td>Learners work in pairs on the lab. Visit each pair.</td></tr><tr><td>45 to 55</td><td>Two learners show their work. Others ask the questions printed here.</td></tr><tr><td>55 to 60</td><td>Name the one idea to remember and what is due.</td></tr></table>'
             '<h2>Safety</h2><p>If a learner tells you about abuse, self-harm or danger, do not investigate. Follow the LIL safeguarding policy the same day. Some learners are 17.</p></section>', toc(c)]
    for w in c["weeks"]:
        parts.append(f'<section class="week" id="{w["id"]}"><h1>{E(w["title"])}</h1>{ul(m["title"] for m in w["missions"])}</section>')
        for m in w["missions"]:
            t = m["task"]
            h = f'<section class="lesson" id="{m["id"]}"><h1>{E(m["title"])}</h1><p class="meta">About {m["minutes"]} minutes</p><h2>Learners should be able to</h2>{ul(m["outcomes"])}'
            if t:
                h += f'<h2>The project</h2><p>{E(_en(t.get("brief")).strip())}</p><p><strong>They hand in:</strong> {E(_en(t.get("deliverable")).strip())}</p><h2>Mark each line</h2>'
                h += "<table><tr><th>It must show</th><th>Met</th><th>Partly</th><th>Not&#160;met</th></tr>" + "".join(f"<tr><td>{E(r)}</td><td></td><td></td><td></td></tr>" for r in rubric_of(t, m["lab"])) + "</table>"
                h += "<h2>Questions and what to listen for</h2><table><tr><th>Question</th><th>A good answer</th></tr>" + "".join(
                    f"<tr><td>{E(_en(q.get('prompt')))}</td><td>{E(_en(q.get('guidance')))}</td></tr>" for q in t.get("questions") or []) + "</table>"
            if m["quiz"]:
                h += "<h2>Quiz answers</h2><ol>"
                for q in m["quiz"]:
                    o, a = (q.get("options") or {}), q.get("answer")
                    o = o.get("en", []) if isinstance(o, dict) else o
                    right = "; ".join(str(o[i]) for i in (a if isinstance(a, list) else [a]) if isinstance(i, int) and not isinstance(i, bool) and i < len(o)) or str(a if a is not None else "")
                    h += f"<li>{E(_en(q.get('prompt')))}<br/><strong>{E(right)}</strong> {E(_en(q.get('feedback')))}</li>"
                h += "</ol>"
            parts.append(h + "</section>")
    return render(parts, title)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--course", action="append")
    ap.add_argument("--path", action="append")
    ap.add_argument("--week", help="with one --course: only this part, for example w01-the-system, as a sample chapter")
    ap.add_argument("--tutor", action="store_true", help="build only the tutor guides (not for publishing)")
    ap.add_argument("--edition", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ps = _y(CONTENT / "paths.yaml")["paths"]
    every = [d.name for d in sorted(CONTENT.iterdir()) if (d / "course.yaml").is_file()]
    cache = {}
    by = lambda i: cache.get(i) or cache.setdefault(i, load(i))
    index = {"edition": a.edition, "files": []}

    def save(kind, ident, name, data):
        (out / name).write_bytes(data)
        index["files"].append({"kind": kind, "id": ident, "name": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        print(f"{name}  {len(data) / 1e6:.1f} MB", flush=True)

    for i in a.course or ([] if a.path else every):
        c = by(i)
        if a.week:
            c = {**c, "sample": "One part of the course book.", "weeks": [w for w in c["weeks"] if w["id"] == a.week]}
            save("chapter", i, f"LIL-{i}-{a.week}.pdf", course_book(c, a.edition))
            continue
        if a.tutor:
            save("tutor", i, f"LIL-{i}-tutor-guide.pdf", tutor_guide(c, a.edition))
            continue
        save("book", i, f"LIL-{i}-course-book.pdf", course_book(c, a.edition))
        save("epub", i, f"LIL-{i}-course-book.epub", course_epub(c, a.edition))
        save("kit", i, f"LIL-{i}-project-kit.zip", project_kit(c, a.edition))
    if not a.tutor:
        for p in ps:
            if p["status"] == "open" and (p["id"] in a.path if a.path else not a.course):
                save("path", p["id"], f"LIL-{p['id']}-path-guide.pdf", path_guide(p, by, a.edition))
        (out / "library.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    main()
