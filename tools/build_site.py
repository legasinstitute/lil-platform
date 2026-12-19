#!/usr/bin/env python3
"""Build the public LIL website (static HTML, no JavaScript, no external requests) from course content.

  python3 tools/build_site.py [--out site/dist]
"""
import argparse
import html
import re
import shutil
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from course_layout import mission_title, week_dirs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
THEME = ROOT / "moodle" / "theme" / "lil"
LEARN = "https://learn.legasinstitute.com/"
PORTAL = "https://my.legasinstitute.com/"
START = PORTAL + "login/"
SIGNUP = PORTAL + "signup/"
ORDER = ["digital-essentials", "online-safety", "ai-for-everyone", "productivity-office", "it-support", "grc-privacy", "data-analysis", "computing-core", "security-operations"]
ENTRY = {"open": "Open to everyone", "essentials": "After Digital Essentials (or a placement check)",
         "digital-essentials": "After Digital Essentials", "computing-core": "After Computing Core"}
REQUIRES = {"open": None, "essentials": "digital-essentials", "digital-essentials": "digital-essentials", "computing-core": "computing-core"}
LEVEL = {"digital-essentials": "Foundations", "online-safety": "Foundations", "ai-for-everyone": "Foundations", "productivity-office": "Foundations", "it-support": "Career path", "grc-privacy": "Career path", "data-analysis": "Career path", "computing-core": "Core", "security-operations": "Career path"}
E = html.escape


def _y(p):
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def _en(x):
    return x.get("en", "") if isinstance(x, dict) else (x or "")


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
        out.append({"id": cid, "title": _en(c.get("title")), "story": _en(c.get("story")), "outcomes": (c.get("outcomes") or {}).get("en", []),
                    "award": _en(c.get("award")) or "Certificate of Participation", "entry": ENTRY.get(str(c.get("entry")), str(c.get("entry"))), "requires": REQUIRES.get(str(c.get("entry"))),
                    "weeks": weeks_n, "level": LEVEL.get(cid, ""), "plan": weeks})
    return out


def page(title, body, current, depth=0):
    up = "../" * depth
    nav = [("index.html", "Home"), ("courses.html", "Courses"), ("how-it-works.html", "How it works"), ("about.html", "About")]
    items = "".join(f'<li><a href="{up}{h}"{" aria-current=page" if h == current else ""}>{t}</a></li>' for h, t in nav)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | Legas Institute of Learning</title>
<meta name="description" content="Legas Institute of Learning (LIL): free, hands-on online courses in digital skills, computing and cybersecurity.">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}styles.css">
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
</div></footer>
<script src="{up}account.js" defer></script>
</body>
</html>
"""


def card(c, depth=0):
    up = "../" * depth
    return (f'<article class="card"><span class="tag">{E(c["level"])}</span><h3><a href="{up}courses/{c["id"]}.html">{E(c["title"])}</a></h3>'
            f'<p>{E(c["story"].split(". ")[0].rstrip(".") + ".")}</p>'
            f'<p class="meta">{c["weeks"]} weeks · {E(c["entry"])}</p></article>')


def build(out):
    cs = courses()
    if out.exists():
        shutil.rmtree(out)
    (out / "courses").mkdir(parents=True)
    (out / "fonts").mkdir()
    shutil.copy(ROOT / "site" / "src" / "styles.css", out / "styles.css")
    shutil.copy(ROOT / "site" / "src" / "account.js", out / "account.js")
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
<p><a class="btn" href="courses.html">Browse the courses</a> <a class="btn ghost" href="how-it-works.html">How it works</a></p>
</section>
<h2>Start here</h2>
<div class="grid">{"".join(card(c) for c in cs)}</div>
<h2>What makes LIL different</h2>
<ol class="steps">
<li><h3>Work on your own machine</h3><p>Each course starts with a setup mission. The free LIL Lab Kit installs the practice files and checks your work on Windows, macOS or Linux.</p></li>
<li><h3>Prove it, don't just watch it</h3><p>Every Mission ends with a lab you complete and a check you run yourself. Modules end with a proof a tutor reviews.</p></li>
<li><h3>Build a real portfolio</h3><p>Your scripts, reports, detection rules and write-ups stay yours, in your own repository, ready to show an employer.</p></li>
</ol>
"""
    (out / "index.html").write_text(page("Free hands-on technology courses", home, "index.html"), encoding="utf-8")

    cat = "<h1>Courses</h1><p class=\"lead\">All courses are free. Start with Foundations if you are new to computers; go straight to Computing Core if you already use a computer confidently.</p>"
    cat += f'<div class="grid">{"".join(card(c) for c in cs)}</div>'
    cat += '<p class="note">More paths are being written, in data, cloud, software and further cybersecurity roles. They will appear here when they are ready to take learners.</p>'
    (out / "courses.html").write_text(page("Courses", cat, "courses.html"), encoding="utf-8")

    for c in cs:
        plan = "".join(f"<li><strong>{E(t)}</strong><ul>{''.join(f'<li>{E(m)}</li>' for m in ms)}</ul></li>" for t, ms in c["plan"])
        outc = "".join(f"<li>{E(o)}</li>" for o in c["outcomes"])
        body = f"""<p><a href="../courses.html">All courses</a></p>
<span class="tag">{E(c['level'])}</span>
<h1>{E(c['title'])}</h1>
<p class="lead">{E(c['story'])}</p>
<p class="meta">{c['weeks']} weeks · {E(c['entry'])} · {E(c['award'])}</p>
<p><a class="btn" href="{PORTAL}go/{c['id']}/">Start this course</a> <a class="btn ghost" href="{SIGNUP}">New here? Create a free account</a></p>
<h2>What you will be able to do</h2><ul>{outc}</ul>
<h2>Week by week</h2><ol class="weeks">{plan}</ol>
"""
        (out / "courses" / f"{c['id']}.html").write_text(page(c["title"], body, "courses.html", depth=1), encoding="utf-8")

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
    (out / "how-it-works.html").write_text(page("How it works", how, "how-it-works.html"), encoding="utf-8")

    about = """<h1>About LIL</h1>
<p class="lead">Legas Institute of Learning is a free online technology institute run like a real institution: clear outcomes, real assessment, named people responsible for quality, and published policies.</p>
<h2>How our courses are made</h2>
<p>We adapt the best openly licensed material and rebuild it around realistic work, practice data and automatic checks. Every course is reviewed and signed off by a subject expert before learners see it. Sources and licences are listed with each Mission.</p>
<h2>Our promise on honesty</h2>
<p>We only describe what exists today. LIL certificates show what you have done at LIL; they are not degrees or diplomas, and we do not promise jobs.</p>
<h2>Contact</h2>
<p>Email <a href="mailto:legasinstitute@gmail.com">legasinstitute@gmail.com</a>.</p>
"""
    (out / "about.html").write_text(page("About", about, "about.html"), encoding="utf-8")

    verify = """<h1>Verify a certificate</h1>
<p class="lead">Every LIL certificate carries a code. Certificate verification opens here when the first certificates are awarded.</p>
"""
    (out / "verify.html").write_text(page("Verify a certificate", verify, ""), encoding="utf-8")
    (out / "404.html").write_text(page("Page not found", "<h1>Page not found</h1><p><a href=\"index.html\">Go to the home page</a></p>", ""), encoding="utf-8")
    return cs


def check(out):
    """Every internal link and asset resolves; every page has one h1 and a lang attribute."""
    errors = []
    for p in out.rglob("*.html"):
        t = p.read_text(encoding="utf-8")
        if t.count("<h1") != 1 or '<html lang="en">' not in t:
            errors.append(f"{p.relative_to(out)}: needs exactly one h1 and lang=en")
        for ref in re.findall(r'(?:href|src)="([^"#]+)"', t):
            if ref.startswith(("http", "mailto:")):
                continue
            if not (p.parent / ref).resolve().is_file():
                errors.append(f"{p.relative_to(out)}: broken link {ref}")
    for ref in re.findall(r"url\(([^)]+)\)", (out / "styles.css").read_text()):
        if not (out / ref).is_file():
            errors.append(f"styles.css: missing {ref}")
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "site" / "dist"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    cs = build(out)
    errs = check(out)
    for e in errs:
        print("ERROR", e)
    print(f"site built: {len(list(out.rglob('*.html')))} pages, {len(cs)} courses, {len(errs)} error(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
