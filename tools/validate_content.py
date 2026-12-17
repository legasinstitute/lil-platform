#!/usr/bin/env python3
"""Validate LIL course content structure.

Usage: python3 tools/validate_content.py [--release] [content_dir]
Draft mode: structure, both languages and required fields.
Release mode: also requires expert sign-off on every Mission.
"""
import sys
from pathlib import Path

import yaml

# English is required. Other languages (fr.md, ...) are optional and checked when present.
MISSION_FILES = ["en.md", "lab.yaml", "check.yaml", "sources.yaml"]
OPTIONAL_LANGS = ("fr",)
FRONT_FIELDS = ["id", "lang", "title", "minutes", "outcomes", "kit", "signoff"]
OPEN_LICENCES = {"CC-BY-SA-4.0", "CC-BY-4.0", "CC0-1.0", "MIT", "CC-BY-NC-SA-4.0", "CC-BY-NC-SA-3.0"}


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("missing front matter")
    end = text.find("\n---", 4)
    if end == -1:
        raise ValueError("front matter not closed")
    return yaml.safe_load(text[4:end]) or {}


def check_mission(mdir, release, errors):
    for name in MISSION_FILES:
        if not (mdir / name).is_file():
            errors.append(f"{mdir}: missing {name}")
    for lang in ("en",) + OPTIONAL_LANGS:
        f = mdir / f"{lang}.md"
        if not f.is_file():
            continue
        try:
            fm = front_matter(f)
        except ValueError as e:
            errors.append(f"{f}: {e}")
            continue
        for field in FRONT_FIELDS:
            if field not in fm:
                errors.append(f"{f}: missing front-matter field '{field}'")
        if fm.get("lang") not in (None, lang):
            errors.append(f"{f}: lang is {fm.get('lang')}, expected {lang}")
        if release:
            so = fm.get("signoff") or {}
            if not so.get("expert") or so.get("expert") == "pending":
                errors.append(f"{f}: expert sign-off required for release")
    src = mdir / "sources.yaml"
    if src.is_file():
        data = yaml.safe_load(src.read_text(encoding="utf-8")) or {}
        if data.get("licence") not in OPEN_LICENCES:
            errors.append(f"{src}: licence must be one of {sorted(OPEN_LICENCES)}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    release = "--release" in sys.argv
    root = Path(args[0]) if args else Path(__file__).resolve().parent.parent / "content"
    errors = []
    courses = [p for p in root.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))] if root.is_dir() else []
    courses += [root / "_templates" / "course-id"] if (root / "_templates" / "course-id").is_dir() else []
    for course in courses:
        if not (course / "course.yaml").is_file():
            errors.append(f"{course}: missing course.yaml")
        for week in sorted(p for p in course.iterdir() if p.is_dir()):
            if not (week / "week.yaml").is_file():
                errors.append(f"{week}: missing week.yaml")
            for mission in sorted(p for p in week.iterdir() if p.is_dir()):
                check_mission(mission, release and "_templates" not in mission.parts, errors)
    for e in errors:
        print("ERROR", e)
    print(f"checked {len(courses)} course(s): {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
