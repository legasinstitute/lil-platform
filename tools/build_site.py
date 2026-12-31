#!/usr/bin/env python3
"""Build the public LIL website (static HTML, no JavaScript, no external requests) from course content.

  python3 tools/build_site.py [--out site/dist]
"""
import argparse
import json
import os
import hashlib
import html
import re
import shutil
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_explainers  # noqa: E402
from course_layout import mission_title, week_dirs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
THEME = ROOT / "moodle" / "theme" / "lil"
LEARN = "https://learn.legasinstitute.com/"
PORTAL = "https://my.legasinstitute.com/"
SITE = "https://legasinstitute.com/"
DESCRIPTION = ("Legas Institute of Learning (LIL): free, hands-on online courses in digital skills, computing, networking, "
               "cloud, cybersecurity, data and AI.")
START = PORTAL + "login/"
SIGNUP = PORTAL + "signup/"
ORDER = ["digital-essentials", "online-safety", "ai-for-everyone", "productivity-office", "it-support", "grc-privacy", "data-analysis", "computing-core", "security-operations", "web-development", "mobile-development", "software-testing", "data-science-ml", "ai-engineering", "cloud-devops", "game-development", "networking", "linux-administration", "application-security", "digital-forensics", "offensive-security", "fintech-payments", "embedded-iot", "ui-ux-design", "visual-communication", "digital-marketing", "video-audio", "technical-writing", "it-project-product"]
ENTRY = {"open": "Open to everyone", "essentials": "After Digital Essentials (or a placement check)",
         "digital-essentials": "After Digital Essentials", "computing-core": "After Computing Core"}
REQUIRES = {"open": None, "essentials": "digital-essentials", "digital-essentials": "digital-essentials", "computing-core": "computing-core"}
LEVEL = {"digital-essentials": "Foundations", "online-safety": "Foundations", "ai-for-everyone": "Foundations", "productivity-office": "Foundations", "it-support": "Career path", "grc-privacy": "Career path", "data-analysis": "Career path", "computing-core": "Core", "security-operations": "Career path"}
E = html.escape


def _y(p):
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def _en(x):
    return x.get("en", "") if isinstance(x, dict) else (x or "")


def paras(text):
    """Render a multi-paragraph welcome/orientation string (paragraphs separated by blank lines)."""
    return "".join(f"<p>{E(par.strip())}</p>" for par in (text or "").split("\n\n") if par.strip())


def courses():
    out = []
    for cid in ORDER:
        d = CONTENT / cid
        c = _y(d / "course.yaml")
        weeks = []
        for w in week_dirs(d):
            wy = _y(w / "week.yaml")
            ms = [mission_title(w / m / "en.md", m) for m in wy.get("missions", [])]
            weeks.append((_en(wy.get("title")), ms))
        weeks_n = int(str(c.get("weeks", 0)).split()[0])
        out.append({"id": cid, "title": _en(c.get("title")), "story": _en(c.get("story")), "welcome": _en(c.get("welcome")), "outcomes": (c.get("outcomes") or {}).get("en", []),
                    "award": _en(c.get("award")) or "Certificate of Participation", "entry": ENTRY.get(str(c.get("entry")), str(c.get("entry"))), "requires": REQUIRES.get(str(c.get("entry"))),
                    "weeks": weeks_n, "level": LEVEL.get(cid, ""), "plan": weeks})
    return out


def _version(name):
    """A short mark of the file's content, so a browser fetches it again only when it changed."""
    return hashlib.sha256((ROOT / "site" / "src" / name).read_bytes()).hexdigest()[:10]


def _short(text, limit=155):
    """The first words of a text for search results and shared links, cut at a word."""
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0].rstrip(",;:.") + "…"


def page(title, body, current, depth=0, path=None, about="", root=False):
    """`path` is the page's address on the site (None: not for search engines). `root` makes every link start at /."""
    up = "/" if root else "../" * depth
    about = _short(about) or DESCRIPTION
    head = f'<link rel="canonical" href="{SITE}{"" if path == "index.html" else path}">' if path else '<meta name="robots" content="noindex">'
    nav = [("index.html", "Home"), ("paths.html", "Paths"), ("how-it-works.html", "How it works"), ("library.html", "Library"), ("setup.html", "Set up"), ("about.html", "About")]
    items = "".join(f'<li><a href="{up}{h}"{" aria-current=page" if h == current else ""}>{t}</a></li>' for h, t in nav)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | Legas Institute of Learning</title>
<meta name="description" content="{E(about)}">
{head}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Legas Institute of Learning">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(about)}">
<meta property="og:image" content="{SITE}share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Legas Institute of Learning: learn technology by doing the real work.">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}styles.css?v={_version("styles.css")}">
<script src="{up}theme.js?v={_version("theme.js")}"></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="{up}index.html"><img src="{up}logo.svg" alt="" width="40" height="40">Legas Institute of Learning</a>
<nav aria-label="Main"><ul>{items}</ul></nav>
<p class="account" data-account><a class="btn ghost small" href="{START}">Log in</a> <a class="btn small" href="{SIGNUP}">Create free account</a></p>
</div></header>
<main id="main" class="wrap">
{body}
</main>
<footer class="site"><div class="wrap">
<p>Legas Institute of Learning (LIL). Free online technology learning.<br>Course content is openly licensed (CC BY-SA 4.0) unless stated otherwise.</p>
<p><a href="{up}verify.html">Verify a certificate</a> · <a href="{START}">Log in</a> · <a href="{SIGNUP}">Create free account</a></p>
<p><a href="{PORTAL}privacy/">Privacy</a> · <a href="{PORTAL}terms/">Terms of use</a> · <a href="{up}about.html">About and contact</a></p>
</div></footer>
<script src="{up}account.js?v={_version("account.js")}" defer></script>
</body>
</html>
"""


def card(c, depth=0):
    up = "../" * depth
    return (f'<article class="card"><span class="tag">{E(c["level"])}</span><h3><a href="{up}courses/{c["id"]}.html">{E(c["title"])}</a></h3>'
            f'<p>{E(c["story"].split(". ")[0].rstrip(".") + ".")}</p>'
            f'<p class="meta">{c["weeks"]} weeks · {E(c["entry"])}</p></article>')


PATH_ENTRY = {"none": "Start here", "foundations": "After the Foundations path",
              "core": "After the Foundations path; begins with Computing Core"}


def paths(cs=None):
    """content/paths.yaml resolved against the built courses. Every course belongs to at least one path."""
    by = {c["id"]: c for c in (cs or courses())}
    out = []
    for p in _y(CONTENT / "paths.yaml")["paths"]:
        ids = list(p.get("courses") or [])
        if p["entry"] == "core" and "computing-core" not in ids:
            ids.insert(0, "computing-core")
        built = [i for i in ids if i in by]
        weeks = sum(by[i]["weeks"] for i in built) + (int(p.get("weeks", 0)) if p["status"] == "coming" else 0)
        out.append({"id": p["id"], "title": p["title"], "school": p["school"], "entry": p["entry"],
                    "entry_label": PATH_ENTRY[p["entry"]], "status": p["status"], "summary": p.get("summary", ""), "welcome": p.get("welcome", ""),
                    "courses": built, "planned": p.get("planned") or [], "capstone": p.get("capstone", ""), "weeks": weeks})
    return out


def path_card(p, up=""):
    tag = "Open" if p["status"] == "open" else "Coming soon"
    n = len(p["courses"]) + (1 if p["status"] == "coming" else 0)
    return (f'<article class="card"><span class="tag{" coral" if p["status"] == "open" else ""}">{tag}</span>'
            f'<h3><a href="{up}paths/{p["id"]}.html">{E(p["title"])}</a></h3><p>{E(p["summary"])}</p>'
            f'<p class="meta">{p["weeks"]} weeks · {n} course{"s" if n != 1 else ""} · {E(p["entry_label"])}</p></article>')


def paths_body(ps, up=""):
    body = ('<h1>Learning paths</h1><p class="lead">Every LIL course belongs to a path. Everyone starts with the '
            'Foundations path; then choose a career path. Courses in a path are taken in order, and each one unlocks the next.</p>')
    schools = []
    for p in ps:
        if p["school"] not in schools:
            schools.append(p["school"])
    for school in schools:
        group = [p for p in ps if p["school"] == school]
        body += f'<h2>{E(school)}</h2><div class="grid">{"".join(path_card(p, up) for p in group)}</div>'
    return body


def build(out):
    cs = courses()
    ps = paths(cs)
    in_path = {cid: [p for p in ps if cid in p["courses"]] for cid in (c["id"] for c in cs)}
    if out.exists():
        shutil.rmtree(out)
    (out / "courses").mkdir(parents=True)
    (out / "paths").mkdir()
    (out / "fonts").mkdir()
    shutil.copy(ROOT / "site" / "src" / "styles.css", out / "styles.css")
    shutil.copy(ROOT / "site" / "src" / "account.js", out / "account.js")
    shutil.copy(ROOT / "site" / "src" / "theme.js", out / "theme.js")
    shutil.copy(ROOT / "site" / "src" / "share.png", out / "share.png")
    for f in ("logo.svg", "favicon.svg"):
        svg = (THEME / "pix" / f).read_text(encoding="utf-8")
        svg = re.sub(r"<metadata>.*?</metadata>", "", svg, flags=re.S)
        (out / f).write_text(svg, encoding="utf-8")
    for f in (THEME / "fonts").iterdir():
        if f.suffix == ".woff2" and "latin-" in f.name and "-ext-" not in f.name or f.name.startswith("LICENSE"):
            shutil.copy(f, out / "fonts" / f.name)

    home = f"""<section class="hero">
<span class="tag coral">Free · Online · Hands-on</span>
<h1>Learn technology by doing the real work.</h1>
<p class="lead">LIL is a free online technology institute. Every course puts you inside a working company, Kestrel Freight &amp; Logistics, where you set up machines, fix problems, investigate incidents and write the reports a real team would expect.</p>
<p><a class="btn" href="paths.html">Browse the paths</a> <a class="btn ghost" href="how-it-works.html">How it works</a></p>
</section>
<h2>Start here: the Foundations path</h2>
<div class="grid">{"".join(path_card(p) for p in ps if p["id"] == "foundations")}</div>
<h2>Career paths open now</h2>
<div class="grid">{"".join(path_card(p) for p in ps if p["id"] != "foundations" and p["status"] == "open")}</div>
<p><a href="paths.html">All {len(ps)} paths, including those being written</a></p>
<h2>What makes LIL different</h2>
<ol class="steps">
<li><h3>Work on your own machine</h3><p>Each course starts with a setup mission. The free LIL Lab Kit installs the practice files and checks your work on Windows, macOS or Linux.</p></li>
<li><h3>Prove it, don't just watch it</h3><p>Every Mission ends with a lab you complete and a check you run yourself. Modules end with a proof a tutor reviews.</p></li>
<li><h3>Build a real portfolio</h3><p>Your scripts, reports, detection rules and write-ups stay yours, in your own repository, ready to show an employer.</p></li>
</ol>
"""
    (out / "index.html").write_text(page("Free hands-on technology courses", home, "index.html", path="index.html"), encoding="utf-8")

    (out / "paths.html").write_text(page("Learning paths", paths_body(ps), "paths.html", path="paths.html", about="Every LIL learning path, from first computer skills to networking, cloud, cybersecurity, data, AI, software and design. All free."), encoding="utf-8")
    # Old links to courses.html keep working: same content.
    (out / "courses.html").write_text(page("Learning paths", paths_body(ps), "paths.html", path="paths.html"), encoding="utf-8")
    titles = {c["id"]: c["title"] for c in cs}
    for p in ps:
        steps = "".join(f'<li><a href="../courses/{cid}.html">{E(titles[cid])}</a></li>' for cid in p["courses"])
        if p["status"] == "coming":
            steps += (f'<li><strong>{E(p["title"])}</strong> <span class="meta">(being written)</span><ul>'
                      + "".join(f"<li>{E(m)}</li>" for m in p["planned"]) + "</ul></li>")
        join = (f'<p><a class="btn" href="{PORTAL}go/path/{p["id"]}/">Join this path</a> <a class="btn ghost" href="{SIGNUP}">New here? Create a free account</a></p>'
                if p["status"] == "open" else '<p class="note">This path is being written. It opens here when every course in it is ready and signed off.</p>')
        body = f"""<p><a href="../paths.html">All paths</a></p>
<span class="tag">{E(p['school'])}</span>
<h1>{E(p['title'])}</h1>
<p class="lead">{E(p['summary'])}</p>
<p class="meta">{p['weeks']} weeks · {E(p['entry_label'])}</p>
{join}
{('<h2>Before you begin</h2>' + paras(p['welcome'])) if p['welcome'] else ''}
<h2>Courses, in order</h2><ol class="weeks">{steps}</ol>
<h2>Final project</h2><p>{E(p['capstone'])}</p>
{download_block(("path",), p["id"])}
"""
        (out / "paths" / f"{p['id']}.html").write_text(page(p["title"], body, "paths.html", depth=1, path=f"paths/{p['id']}.html", about=p["summary"]), encoding="utf-8")

    for c in cs:
        plan = "".join(f"<li><strong>{E(t)}</strong><ul>{''.join(f'<li>{E(m)}</li>' for m in ms)}</ul></li>" for t, ms in c["plan"])
        outc = "".join(f"<li>{E(o)}</li>" for o in c["outcomes"])
        part = " · ".join(f'<a href="../paths/{p["id"]}.html">{E(p["title"])}</a>' for p in in_path[c["id"]])
        body = f"""<p><a href="../paths.html">All paths</a> › {part}</p>
<span class="tag">Course</span>
<h1>{E(c['title'])}</h1>
<p class="lead">{E(c['story'])}</p>
<p class="meta">{c['weeks']} weeks · {E(c['award'])} · part of {part}</p>
<p><a class="btn" href="{PORTAL}go/{c['id']}/">Start this course</a> <a class="btn ghost" href="{SIGNUP}">New here? Create a free account</a></p>
{('<h2>Before you begin</h2>' + paras(c['welcome'])) if c['welcome'] else ''}
<h2>What you will be able to do</h2><ul>{outc}</ul>
<h2>Week by week</h2><ol class="weeks">{plan}</ol>
{download_block(("book", "epub", "kit"), c["id"])}
"""
        (out / "courses" / f"{c['id']}.html").write_text(page(c["title"], body, "paths.html", depth=1, path=f"courses/{c['id']}.html", about=c["story"]), encoding="utf-8")

    how = """<h1>How it works</h1>
<ol class="steps">
<li><h3>Create your free account</h3><p>Sign in once for the learning platform. You can use a passkey (face or fingerprint) instead of a password.</p></li>
<li><h3>Set up your machine</h3><p>The first Mission of every course installs the tools you need and the LIL Lab Kit, then checks everything works.</p></li>
<li><h3>Do the Missions</h3><p>Each Mission has a ticket from someone at KFL, a short explanation, a worked example, a lab and a quick check you can retry.</p></li>
<li><h3>Pass the proofs</h3><p>At the end of each module you submit a proof (a report, a tool, an investigation). A tutor reviews it against a published rubric.</p></li>
<li><h3>Earn your certificate</h3><p>Complete the course requirements to receive a certificate that anyone can verify on this site.</p></li>
</ol>
<h2>What you need</h2>
<ul><li>A laptop or desktop computer (Windows, macOS or Linux).</li><li>An internet connection to download course files; many labs then work offline.</li><li>A few hours each week. Courses are self-paced.</li></ul>
"""
    (out / "how-it-works.html").write_text(page("How it works", how, "how-it-works.html", path="how-it-works.html", about="How LIL works: a free account, a set-up lesson, hands-on lessons with checks, work marked by tutors, and a certificate that anyone can verify."), encoding="utf-8")

    about = """<h1>About LIL</h1>
<p class="lead">Legas Institute of Learning is a free online technology institute run like a real institution: clear outcomes, real assessment, named people responsible for quality, and published policies.</p>
<h2>How our courses are made</h2>
<p>We adapt the best openly licensed material and rebuild it around realistic work, practice data and automatic checks. Every course is reviewed and signed off by a subject expert before learners see it. Sources and licences are listed with each Mission.</p>
<h2>Our promise on honesty</h2>
<p>We only describe what exists today. LIL certificates show what you have done at LIL; they are not degrees or diplomas, and we do not promise jobs.</p>
<h2>Contact</h2>
<p>Email <a href="mailto:legasinstitute@gmail.com">legasinstitute@gmail.com</a>.</p>
"""
    (out / "about.html").write_text(page("About", about, "about.html", path="about.html", about="Who we are, how our courses are made, and how to reach us."), encoding="utf-8")

    verify = f"""<h1>Verify a certificate</h1>
<p class="lead">Every LIL certificate carries a unique code. Enter it on the verification page, or scan the QR code on the certificate, to confirm it is genuine.</p>
<p><a class="btn" href="{PORTAL}verify/">Verify a certificate</a></p>
<p>LIL certificates show what you have done at LIL. They are not government-accredited degrees or diplomas.</p>
"""
    (out / "setup.html").write_text(page("Set up your computer", setup_page(cs), "setup.html", path="setup.html", about="Set up a Windows, macOS or Linux computer for LIL courses with the free Lab Kit."), encoding="utf-8")
    (out / "interactive.html").write_text(page("Interactive lessons", interactive_page(cs), "library.html", path="interactive.html", about="Step through networking, Linux, cloud, security, data and AI ideas in your browser. Free, no account needed."), encoding="utf-8")
    (out / "library.html").write_text(page("Library", library_page(cs, paths(cs)), "library.html", path="library.html", about="Free books, guides and project kits for every LIL course and path."), encoding="utf-8")
    (out / "verify.html").write_text(page("Verify a certificate", verify, "", path="verify.html", about="Check that a Legas Institute of Learning certificate is genuine."), encoding="utf-8")
    (out / "404.html").write_text(page("Page not found", "<h1>Page not found</h1><p>The address may be old or mistyped.</p><p><a class=\"btn\" href=\"/index.html\">Go to the home page</a> <a class=\"btn ghost\" href=\"/paths.html\">See all paths</a></p>", "", root=True), encoding="utf-8")
    return cs


def search_files(out):
    """robots.txt and sitemap.xml: every page that names itself as the right address, and every interactive lesson."""
    urls = []
    for p in sorted(out.rglob("*.html")):
        m = re.search(r'<link rel="canonical" href="([^"]+)">', p.read_text(encoding="utf-8"))
        rel = p.relative_to(out).as_posix()
        if (m and m.group(1) == SITE + ("" if rel == "index.html" else rel)) or rel.startswith("explainers/"):
            urls.append(SITE + ("" if rel == "index.html" else rel))
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{E(u)}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    return len(urls)


def check(out):
    """Every internal link and asset resolves; every page has one h1 and a lang attribute."""
    errors = []
    for p in out.rglob("*.html"):
        t = p.read_text(encoding="utf-8")
        t = re.sub(r'(<script type="application/json"[^>]*>).*?</script>', r"\1</script>", t, flags=re.S)  # lesson data is not markup
        if t.count("<h1") != 1 or '<html lang="en">' not in t:
            errors.append(f"{p.relative_to(out)}: needs exactly one h1 and lang=en")
        for ref in re.findall(r'(?:href|src)="([^"#]+)"', t):
            if ref.startswith(("http", "mailto:", "downloads/", "../downloads/")):  # downloads/ is published separately by the deploy
                continue
            ref = ref.split("?")[0]
            if ref.startswith("/"):
                ref = str(out / ref[1:])
            if not (p.parent / ref).resolve().is_file():
                errors.append(f"{p.relative_to(out)}: broken link {ref}")
    for ref in re.findall(r"url\(([^)]+)\)", (out / "styles.css").read_text()):
        if not (out / ref).is_file():
            errors.append(f"styles.css: missing {ref}")
    return errors


def downloads():
    """Lab Kit files published at /downloads/ (built by the deploy workflow). Empty when building locally."""
    p = Path(os.environ.get("LIL_DOWNLOADS_JSON", ROOT / "dist" / "downloads.json"))
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def library():
    """Books, kits and guides published at /downloads/library/ (tools/build_books.py). Empty when not built."""
    p = Path(os.environ.get("LIL_LIBRARY_JSON", ROOT / "dist" / "library.json"))
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


LIB_LABEL = {"book": "Course book (PDF)", "epub": "Course book for phones (EPUB)", "kit": "Project kit (ZIP)", "path": "Path guide (PDF)"}


def library_links(kinds, ident, up=""):
    fs = [f for f in library().get("files", []) if f["id"] == ident and f["kind"] in kinds]
    return "".join(f'<li><a href="{up}downloads/library/{E(f["name"])}">{LIB_LABEL[f["kind"]]}</a>, {max(f["size"] / 1e6, 0.1):.1f} MB</li>' for f in fs)


def download_block(kinds, ident):
    links = library_links(kinds, ident, "../")
    return f'<h2>Free downloads</h2><ul>{links}</ul><p><a href="../library.html">Everything in the library</a></p>' if links else ""


def library_page(cs, ps):
    lib = library()
    body = ('<h1>Library</h1><p class="lead">Free books, guides and project kits for every course and path. Read them offline, print them, share them.</p>'
            '<p>The course book holds every lesson. The project kit holds an editable workbook, a progress tracker, portfolio templates and the programs used in the lessons. '
            'All are licensed CC BY-SA 4.0.</p>'
            '<p>New: <a href="interactive.html">interactive lessons</a> you can step through in the browser.</p>')
    if not lib:
        return body + "<p>The library is being prepared.</p>"
    body += f'<p class="meta">Edition of {E(lib["edition"])}. <a href="downloads/library/SHA256SUMS">File checksums</a></p><h2>Path guides</h2><p>Start here: one guide per path, with the plan and the portfolio checklist.</p><div class="grid">'
    body += "".join(f'<article class="card"><h3><a href="paths/{p["id"]}.html">{E(p["title"])}</a></h3><ul>{library_links(("path",), p["id"])}</ul></article>' for p in ps if p["status"] == "open")
    body += '</div><h2>Course books and project kits</h2><div class="grid">'
    body += "".join(f'<article class="card"><h3><a href="courses/{c["id"]}.html">{E(c["title"])}</a></h3><ul>{library_links(("book", "epub", "kit"), c["id"])}</ul></article>' for c in cs)
    return body + "</div>"


def interactive_page(cs):
    cat = build_explainers.catalogue()
    n = sum(len(v) for v in cat.values())
    body = (f'<h1>Interactive lessons</h1><p class="lead">{n} small pictures you can step through. Each one explains a single idea with a real case, and ends with questions.</p>'
            '<p>They are part of the lessons in each course. You can also open them here, without an account.</p>')
    for c in cs:
        if c["id"] in cat:
            body += (f'<h2 id="{c["id"]}">{E(c["title"])}</h2><ul>'
                     + "".join(f'<li><a href="explainers/{c["id"]}/{name}.html">{E(t)}</a></li>' for name, t, _ in cat[c["id"]]) + "</ul>")
    return body


def setup_page(cs):
    d = downloads()
    files = {f["kind"]: f for f in d.get("files", [])}
    def row(kind, label):
        f = files.get(kind)
        size = f" ({f['size_mb']} MB)" if f else ""
        sha = f'<br><span class="meta">SHA-256: <code>{E(f["sha256"])}</code></span>' if f else ""
        return f'<li><a class="btn small" href="downloads/{E(f["name"]) if f else "lil-labkit-" + kind + (".zip" if kind == "windows-x64" else ".tar.gz")}">{label}{size}</a>{sha}</li>'
    version = f"Lab Kit version {E(d['version'])}. " if d.get("version") else ""
    course_links = "".join(f'<li><a href="courses/{c["id"]}.html">{E(c["title"])}</a>: <code>lil-check setup-check {c["id"]}</code></li>' for c in cs)
    return f"""<h1>Set up your computer</h1>
<p class="lead">Every LIL course is hands-on: you do the work on your own computer, with real tools, and the free LIL Lab Kit checks it. Set up once before each course. It takes 20 to 40 minutes.</p>
<h2>1. What you need</h2>
<p>A computer with Windows 10 or 11, Ubuntu 22.04 or newer, or macOS 13 or newer; 4 GB RAM; 20 GB free space; internet for the downloads. A phone can read lessons but cannot do the labs.</p>
<h2 id="downloads">2. Download the LIL Lab Kit</h2>
<p>{version}Free and open source. Only download it from this page.</p>
<ul class="downloads">{row("windows-x64", "Download for Windows")}{row("ubuntu", "Download for Linux and macOS")}</ul>
<h2>3. Check the download (recommended)</h2>
<p>Make sure the file is exactly the one we published. The result must match the SHA-256 shown above.</p>
<p><strong>Windows</strong> (PowerShell, in your Downloads folder):</p><pre><code>Get-FileHash .\\lil-labkit-windows-x64.zip</code></pre>
<p><strong>Linux</strong>: <code>sha256sum lil-labkit-ubuntu.tar.gz</code> &nbsp; <strong>macOS</strong>: <code>shasum -a 256 lil-labkit-ubuntu.tar.gz</code></p>
<h2>4. Install it</h2>
<p><strong>Windows:</strong> right-click the zip, choose <em>Extract All</em>, open the folder and double-click <code>install.cmd</code>. Nothing else is needed: Python is included.</p>
<p><strong>Linux and macOS</strong> (Terminal; macOS needs Python first: <code>brew install python</code>):</p>
<pre><code>tar xzf lil-labkit-ubuntu.tar.gz
bash lil-labkit-*/install.sh</code></pre>
<p>Then open a new terminal and run:</p><pre><code>lil-check doctor</code></pre><p>Every line should say PASS.</p>
<h2>5. Install your course's tools</h2>
<p>Each course needs a few free tools. Your course's first lesson, and the course page in your LIL dashboard, list them with copy-and-paste commands for Windows, Linux and macOS. When you are done, this command checks everything for that course:</p>
<pre><code>lil-check setup-check &lt;course&gt;</code></pre>
<p>for example <code>lil-check setup-check digital-essentials</code>.</p>
<ul>{course_links}</ul>
<h2>Problems?</h2>
<ul><li><code>lil-check</code> "not recognised": close and reopen the terminal.</li>
<li>Windows blocks <code>install.cmd</code> ("Windows protected your PC"): choose <em>More info</em>, check the publisher and file hash above, then <em>Run anyway</em>.</li>
<li>Company laptop blocks installs: ask your IT team, or use a personal computer.</li></ul>
"""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "site" / "dist"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    cs = build(out)
    errs = []
    n = build_explainers.build(out / "explainers", errs)
    listed = search_files(out)
    errs += check(out)
    for e in errs:
        print("ERROR", e)
    print(f"site built: {len(list(out.rglob('*.html')))} pages, {len(cs)} courses, {len(paths(cs))} paths, {n} interactive lessons, {listed} in the sitemap, {len(errs)} error(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
