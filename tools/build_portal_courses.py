#!/usr/bin/env python3
"""Write the course catalogue the learner portal shows (portal/courses.json), from content/*/course.yaml."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_setup_missions as setup  # noqa: E402
import build_site  # noqa: E402


def _plain(md_line):
    return md_line.lstrip("- ").replace("**", "")


def setup_for(cid):
    spec = setup.MANIFEST["courses"].get(cid)
    if not spec:
        return None
    ids = spec["before_week_1"]
    win, apt, brew, pip, pipx, other = setup.tool_lines([i for i in ids if i != "labkit-essentials"])
    return {
        "tools": [{"name": setup.TOOLS[i]["name"], "purpose": setup.TOOLS[i]["purpose"]} for i in ids],
        "windows": win, "linux": (["sudo apt update"] + apt) if apt else [], "macos": brew,
        "python": (["python3 -m venv ~/lil-venv", "source ~/lil-venv/bin/activate   # Windows: ~/lil-venv/Scripts/Activate.ps1"] + pip) if pip else [],
        "pipx": (["pipx ensurepath"] + pipx) if pipx else [],
        "notes": [_plain(o) for o in other], "wsl": "wsl" in ids,
        "check": f"lil-check setup-check {cid}",
    }


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "portal" / "courses.json"))
    a = p.parse_args(argv)
    keep = ("id", "title", "story", "welcome", "outcomes", "award", "entry", "requires", "weeks", "level")
    cs = build_site.courses()
    import build_moodle_bundle as bmb
    tasks, work = {}, {}
    for course in sorted(p for p in bmb.CONTENT.iterdir() if (p / "course.yaml").is_file()):
        for sec in bmb.bundle(course, [])["sections"]:
            tasks.update({a["idnumber"]: a["check"] for a in sec["activities"] if a["kind"] == "task" and a["check"]})
            work.update({a["idnumber"]: dict(a["work"] or {}, title=a["name"].removeprefix("Task: "), week=sec["name"])
                         for a in sec["activities"] if a["kind"] == "task" and not a["check"]})
    data = {"courses": [dict({k: c[k] for k in keep}, setup=setup_for(c["id"])) for c in cs], "paths": build_site.paths(cs), "tasks": tasks, "work": work}
    Path(a.out).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"portal catalogue: {len(data['courses'])} courses, {len(data['paths'])} paths, {len(tasks)} checked tasks, {len(work)} marked by tutors -> {a.out}")


if __name__ == "__main__":
    main()
