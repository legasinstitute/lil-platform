#!/usr/bin/env python3
"""Export LIL quiz banks (Mission checks, week checks) to Moodle XML question banks.

Options are stored correct-first in some banks; every exported question has <shuffleanswers>1</shuffleanswers>,
so Moodle shuffles the options for each attempt. One XML file per course, one question category per week and Mission.

  python3 tools/export_moodle.py            # write build/moodle/<course>.xml
  python3 tools/export_moodle.py --check    # validate only (used in CI)
"""
import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"


def _text(parent, tag, value, fmt=None):
    el = ET.SubElement(parent, tag, {"format": fmt} if fmt else {})
    ET.SubElement(el, "text").text = value
    return el


def _category(quiz, path):
    q = ET.SubElement(quiz, "question", {"type": "category"})
    _text(q, "category", f"$course$/top/{path}")


def _questions(bank):
    for q in bank.get("questions", []) or []:
        yield q


def _add(quiz, q, qid, errors, where):
    if q.get("type", "single") != "single":
        errors.append(f"{where} {qid}: unsupported type {q.get('type')}")
        return
    prompt = (q.get("prompt") or {}).get("en")
    opts = (q.get("options") or {}).get("en") or []
    ans = q.get("answer")
    if not prompt or len(opts) < 2 or not isinstance(ans, int) or not 0 <= ans < len(opts):
        errors.append(f"{where} {qid}: needs an English prompt, 2+ options and a valid answer index")
        return
    if len(set(opts)) != len(opts):
        errors.append(f"{where} {qid}: duplicate options")
    el = ET.SubElement(quiz, "question", {"type": "multichoice"})
    _text(el, "name", qid)
    _text(el, "questiontext", prompt, "plain_text")
    fb = (q.get("feedback") or {}).get("en")
    if fb:
        _text(el, "generalfeedback", fb, "plain_text")
    ET.SubElement(el, "defaultgrade").text = "1"
    ET.SubElement(el, "single").text = "true"
    ET.SubElement(el, "shuffleanswers").text = "1"
    ET.SubElement(el, "answernumbering").text = "abc"
    for i, o in enumerate(opts):
        a = ET.SubElement(el, "answer", {"fraction": "100" if i == ans else "0", "format": "plain_text"})
        ET.SubElement(a, "text").text = o


def export(course_dir, errors):
    quiz = ET.Element("quiz")
    n = 0
    course = course_dir.name
    for week in sorted(p for p in course_dir.iterdir() if p.is_dir() and not p.name.startswith("_")):
        wc = week / "week-check.yaml"
        if wc.is_file():
            bank = yaml.safe_load(wc.read_text(encoding="utf-8")) or {}
            _category(quiz, f"LIL/{course}/{week.name}/week-check")
            for q in _questions(bank):
                _add(quiz, q, f"{week.name}-{q.get('id')}", errors, str(wc.relative_to(ROOT)))
                n += 1
        for m in sorted(p for p in week.iterdir() if p.is_dir()):
            ck = m / "check.yaml"
            if not ck.is_file():
                continue
            bank = yaml.safe_load(ck.read_text(encoding="utf-8")) or {}
            qs = list(_questions(bank))
            if not qs:
                continue
            _category(quiz, f"LIL/{course}/{week.name}/{m.name}")
            for q in qs:
                _add(quiz, q, f"{week.name}-{m.name}-{q.get('id')}", errors, str(ck.relative_to(ROOT)))
                n += 1
    return quiz, n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--out", default=str(ROOT / "build" / "moodle"))
    a = ap.parse_args(argv)
    errors, total = [], 0
    out = Path(a.out)
    for course in sorted(p for p in CONTENT.iterdir() if (p / "course.yaml").is_file()):
        quiz, n = export(course, errors)
        total += n
        data = ET.tostring(quiz, encoding="utf-8", xml_declaration=True)
        ET.fromstring(data)  # round-trip parse
        if not a.check:
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{course.name}.xml").write_bytes(data)
        print(f"{course.name}: {n} questions")
    for e in errors:
        print("ERROR", e)
    print(f"moodle export {'checked' if a.check else 'written'}: {total} questions, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
