#!/usr/bin/env python3
"""Build one JSON import bundle per course for deploy/moodle/lil_import.php.

Each bundle holds the course details, one section per week (setup week first), a page per Mission
(the English Markdown, rendered by Moodle), a quiz per Mission check and a quiz per week check
(Moodle XML embedded; options shuffle on every attempt).

  python3 tools/build_moodle_bundle.py [--out build/moodle-import]
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from course_layout import body, mission_title, week_dirs  # noqa: E402
from export_moodle import _add  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
WEEK_DRAW = 10
SITE = "https://legasinstitute.com/explainers"


def with_explainer(md, course, name):
    """Put the interactive picture right after the lesson's **Interactive:** line, with a link for people who cannot see the frame."""
    md = re.sub(r"(?m)^(\*\*From:\*\* .*?\S) *$", r"\1  ", md)      # From and Subject on two lines
    line = re.search(r"(?m)^\*\*Interactive:\*\* (.+?)$", md)
    if not line:
        return md
    title = re.sub(r"[*`_]", "", line[1].split(". ")[0]).strip().replace('"', "&quot;")
    url = f"{SITE}/{course}/{name}.html"
    frame = (f'\n\n<div class="lil-explainer"><iframe src="{url}" title="Interactive: {title}" loading="lazy" allowfullscreen></iframe></div>\n\n'
             f'[Open this picture on its own page]({url})\n')
    return md[:line.end()] + frame + md[line.end():]


def _y(p):
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def _quiz_xml(questions, prefix, errors, where):
    quiz = ET.Element("quiz")
    n = 0
    for q in questions:
        _add(quiz, q, f"{prefix}-{q.get('id')}", errors, where)
        n += 1
    return ET.tostring(quiz, encoding="unicode"), n


def _title(x):
    return (x or {}).get("en", "") if isinstance(x, dict) else str(x or "")


def _check_names():
    import sys
    sys.path.insert(0, str(ROOT / "labkits" / "lil-check"))
    from lilcheck.cli import ALL_CHECKS
    return set(ALL_CHECKS)


CHECK_NAMES = None


def task_for(md):
    """The lil-check check this Mission's lab uses (first `lil-check NAME` that is a real check), or None."""
    global CHECK_NAMES
    if CHECK_NAMES is None:
        CHECK_NAMES = _check_names()
    for name in re.findall(r"lil-check ([a-z0-9][a-z0-9-]+)", md):
        if name in CHECK_NAMES:
            return name
    return None


def work_for(mission):
    """The graded brief of a Mission (task.yaml), in English, or None. `guidance` is for tutors only."""
    if not (mission / "task.yaml").is_file():
        return None
    t = _y(mission / "task.yaml")
    return {"brief": _title(t.get("brief")), "deliverable": _title(t.get("deliverable")),
            "questions": [{"ask": _title(q.get("prompt")), "guidance": _title(q.get("guidance"))} for q in t.get("questions") or []],
            "rubric": list((t.get("rubric") or {}).get("en") or [])}


def brief_md(work, marked=True):
    """The part of the brief that learners see. A tutor marks evidence tasks; lil-check marks the others."""
    make, ready = ("Hand in", "A tutor checks that") if marked else ("Make", "Your work is ready when")
    ask = "\n".join(f"{i}. {q['ask']}" for i, q in enumerate(work["questions"], 1))
    must = "\n".join(f"- {r}" for r in work["rubric"])
    return (f"**Your task**\n\n{work['brief']}\n\n**{make}**\n\n{work['deliverable']}\n\n"
            f"**{'Answer these in your write-up' if marked else 'Be ready to explain'}**\n\n{ask}\n\n**{ready}**\n\n{must}")


def task_intro(check, work=None):
    if check:
        return (f"{brief_md(work, False)}\n\n**Show that it works**\n\n" if work else "") + (f"Do this Mission's lab on your computer, then run:\n\n    lil-check {check}\n\n"
                "When the lab passes, lil-check prints your **task code** (TASK-XXXXX-XXXXX). Paste it below and submit. "
                "The code is checked straight away and opens the questions about your work.\n\n"
                "No task code yet? Save your lab key once: `lil-check login YOUR-LAB-KEY` (the key is on your course page in your LIL account).")
    how = ("**How to hand in**\n\nAdd your files (up to 5, 10 MB each) and your write-up, then submit. For a repository, paste its link in "
           "the write-up. Submitting opens the next step at once. A tutor marks your work: you get an email, and the feedback is on this "
           "page. If it needs more work, improve it and submit again here, as often as you need.\n\n"
           "Remove passwords, keys and other people's personal details before you hand in.")
    return f"{brief_md(work)}\n\n{how}" if work else how


def bundle(course_dir, errors):
    c = _y(course_dir / "course.yaml")
    cid = c.get("id", course_dir.name)
    outcomes = "\n".join(f"- {o}" for o in (c.get("outcomes") or {}).get("en", []))
    summary = f"{_title(c.get('story'))}\n\n**What you will be able to do**\n\n{outcomes}\n\n**Award:** {_title(c.get('award'))}"
    sections = []
    for week in week_dirs(course_dir):
        w = _y(week / "week.yaml")
        acts = []
        for mid in w.get("missions", []):
            m = week / mid
            md = (m / "en.md").read_text(encoding="utf-8") if (m / "en.md").is_file() else ""
            if not md:
                errors.append(f"{m}: missing en.md")
                continue
            title = mission_title(m / "en.md", mid)
            acts.append({"kind": "page", "idnumber": f"{cid}-{week.name}-{mid}", "name": title,
                         "markdown": with_explainer(body(md), course_dir.name, f"{week.name}-{mid}")})
            if (m / "lab.yaml").is_file() and not mid.startswith("m0"):
                chk, work = task_for(md), work_for(m)
                acts.append({"kind": "task", "idnumber": f"{cid}-{week.name}-{mid}-task", "name": f"Task: {title}",
                             "check": chk, "intro": task_intro(chk, work), "work": work})
            ck = m / "check.yaml"
            if ck.is_file():
                qs = _y(ck).get("questions") or []
                if qs:
                    xml, n = _quiz_xml(qs, f"{week.name}-{mid}", errors, str(ck.relative_to(ROOT)))
                    acts.append({"kind": "quiz", "idnumber": f"{cid}-{week.name}-{mid}-check", "name": f"Check: {title}",
                                 "xml": xml, "count": n, "draw": 0})
        wc = week / (w.get("check") or "week-check.yaml")
        if wc.is_file():
            qs = _y(wc).get("questions") or []
            if qs:
                xml, n = _quiz_xml(qs, f"{week.name}-week", errors, str(wc.relative_to(ROOT)))
                acts.append({"kind": "quiz", "idnumber": f"{cid}-{week.name}-week-check", "name": f"Week check: {_title(w.get('title'))}",
                             "xml": xml, "count": n, "draw": min(WEEK_DRAW, n)})
        sections.append({"name": _title(w.get("title")) or week.name, "idnumber": week.name, "activities": acts})
    return {"format": 1, "course": {"idnumber": cid, "shortname": cid, "fullname": _title(c.get("title")), "summary": summary},
            "sections": sections}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "build" / "moodle-import"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    errors, out = [], Path(a.out)
    for course in sorted(p for p in CONTENT.iterdir() if (p / "course.yaml").is_file()):
        b = bundle(course, errors)
        pages = sum(x["kind"] == "page" for s in b["sections"] for x in s["activities"])
        quizzes = sum(x["kind"] == "quiz" for s in b["sections"] for x in s["activities"])
        tasks = sum(x["kind"] == "task" for s in b["sections"] for x in s["activities"])
        print(f"{course.name}: {len(b['sections'])} sections, {pages} pages, {tasks} tasks, {quizzes} quizzes")
        if not a.check:
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{course.name}.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    for e in errors:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
