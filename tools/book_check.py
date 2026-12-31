#!/usr/bin/env python3
"""Does a lesson stand on its own? Checks lessons marked `book: complete` against content/_templates/BOOK-STANDARD.md,
and reports how far each course has come. Usage: python3 tools/book_check.py [COURSE ...]"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from course_layout import body, front_matter, week_dirs  # noqa: E402

CONTENT = Path(__file__).resolve().parent.parent / "content"
PARTS = ["Ticket", "Before you begin", "Concept", "Watch it done", "Lab", "Common mistakes", "Go deeper", "Check yourself", "Your variation", "Workplace note"]
LAZY = re.compile(r"(?mi)^\s*(?:\d+\.|[-*])\s*(explore|set up|configure|build|document|design|create)\b[^`\n]{0,160}$")


def problems(md):
    text = body(md)
    heads = re.findall(r"(?m)^## (.+)$", text)
    out = [f"missing part: {p}" for p in PARTS if not any(h.strip() == p for h in heads)]
    prose = re.sub(r"(?ms)^```.*?^```", "", text)
    if len(prose.split()) < 2500:
        out.append(f"only {len(prose.split())} words of explanation")
    if len(re.findall(r"(?m)^```", text)) // 2 < 12:
        out.append("fewer than 12 worked blocks")
    if len(re.findall(r"(?i)\*\*try it yourself|on your own", prose)) < 1:
        out.append("no practice rounds")
    if not re.search(r"(?i)\*\*(example |one good )?answers?\b|## Solution", prose):
        out.append("practice without answers")
    if prose.count("\n|") < 12:
        out.append("no tables to look things up in")
    m = re.search(r"(?ms)^## Lab\n(.*?)(?=^## (?!Part)|\Z)", prose)
    out += [f"an instruction without its steps: {x.group(0).strip()[:90]}" for x in LAZY.finditer(m[1] if m else "")]
    return out


def main():
    bad = 0
    for d in sorted(p for p in CONTENT.iterdir() if (p / "course.yaml").is_file() and (len(sys.argv) < 2 or p.name in sys.argv[1:])):
        done = total = words = 0
        for f in (m for w in week_dirs(d) for m in sorted(w.glob("*/en.md"))):
            md = f.read_text(encoding="utf-8")
            total += 1
            words += len(body(md).split())
            if front_matter(md).get("book") == "complete":
                done += 1
                for p in problems(md):
                    bad += 1
                    print(f"{f.relative_to(CONTENT)}: {p}")
        print(f"{d.name:24} {done:3} of {total:3} lessons complete, {words // max(1, total):5} words a lesson")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
