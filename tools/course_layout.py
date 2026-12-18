"""Shared helpers: the order of a course's week folders and a Mission's title from its front matter."""
import re
from pathlib import Path

import yaml

_RANK = {"c": 1, "r": 2}  # capstone after the teaching weeks, residency last; w and s folders keep their own order


def week_dirs(course_dir: Path):
    weeks = [p for p in course_dir.iterdir() if p.is_dir() and (p / "week.yaml").is_file()]
    def natural(name):
        return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]
    return sorted(weeks, key=lambda p: (_RANK.get(p.name[0], 0), natural(p.name)))


def front_matter(md: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", md, re.S)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


def mission_title(md_path: Path, default: str) -> str:
    if not md_path.is_file():
        return default
    md = md_path.read_text(encoding="utf-8")
    t = front_matter(md).get("title")
    if t:
        return str(t)
    h = re.search(r"(?m)^#\s+(.+)$", md)
    return h.group(1).strip() if h else default


def body(md: str) -> str:
    """The Markdown without its front matter."""
    return re.sub(r"^---\n.*?\n---\n", "", md, count=1, flags=re.S).lstrip()
