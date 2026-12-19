#!/usr/bin/env python3
"""Write the course catalogue the learner portal shows (portal/courses.json), from content/*/course.yaml."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "portal" / "courses.json"))
    a = p.parse_args(argv)
    keep = ("id", "title", "story", "outcomes", "award", "entry", "requires", "weeks", "level")
    data = [{k: c[k] for k in keep} for c in build_site.courses()]
    Path(a.out).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"portal catalogue: {len(data)} courses -> {a.out}")


if __name__ == "__main__":
    main()
