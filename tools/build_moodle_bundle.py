#!/usr/bin/env python3
"""Build one JSON import bundle per course for deploy/moodle/lil_import.php.

Each bundle holds the course details, one section per week (setup week first), a page per Mission
(the English Markdown, rendered by Moodle), a quiz per Mission check and a quiz per week check
(Moodle XML embedded; options shuffle on every attempt).

  python3 tools/build_moodle_bundle.py [--out build/moodle-import]
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_moodle import _add  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
WEEK_DRAW = 10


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


def bundle(course_dir, errors):
    c = _y(course_dir / "course.yaml")
    cid = c.get("id", course_dir.name)
    outcomes = "\n".join(f"- {o}" for o in (c.get("outcomes") or {}).get("en", []))
    summary = f"{_title(c.get('story'))}\n\n**What you will be able to do**\n\n{outcomes}\n\n**Award:** {_title(c.get('award'))}"
    sections = []
    for week in sorted(p for p in course_dir.iterdir() if p.is_dir() and (p / "week.yaml").is_file()):
        w = _y(week / "week.yaml")
        acts = []
        for mid in w.get("missions", []):
            m = week / mid
            md = (m / "en.md").read_text(encoding="utf-8") if (m / "en.md").is_file() else ""
            if not md:
                errors.append(f"{m}: missing en.md")
                continue
            title = md.splitlines()[0].lstrip("# ").strip() if md.startswith("#") else mid
            acts.append({"kind": "page", "idnumber": f"{cid}-{week.name}-{mid}", "name": title, "markdown": md})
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
        print(f"{course.name}: {len(b['sections'])} sections, {pages} pages, {quizzes} quizzes")
        if not a.check:
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{course.name}.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    for e in errors:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
