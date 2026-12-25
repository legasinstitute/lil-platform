#!/usr/bin/env python3
"""Turn each mission's explainer.yaml into a standalone step-through HTML page.

Finds content/<course>/<week>/<module>/explainer.yaml, injects it (as JSON) into the shared player
template, and writes build/explainers/<course>/<module>.html. No per-mission code: the player
renders the declared primitives and steps. Run after validate_content.py.

Usage: python3 tools/build_explainers.py [content_dir] [out_dir]
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / "tools/explainer-player/template.html").read_text(encoding="utf-8")


def build(content_dir: Path, out_dir: Path) -> int:
    n = 0
    # Premium interactive HTML explainers: copy through as-is.
    for ex in sorted(content_dir.glob("*/*/*/explainer.html")):
        if "_templates" in ex.parts:
            continue
        course, module = ex.parts[-4], ex.parts[-2]
        dest = out_dir / course / f"{module}.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(ex.read_text(encoding="utf-8"), encoding="utf-8")
        n += 1
        print(f"built {dest}")
    # Legacy 3D explainers (optional).
    for ex in sorted(content_dir.glob("*/*/*/explainer.yaml")):
        if "_templates" in ex.parts:
            continue
        data = yaml.safe_load(ex.read_text(encoding="utf-8")) or {}
        title = (data.get("title") or {}).get("en", "Explainer")
        html = (TEMPLATE.replace("__EXPLAINER_JSON__", json.dumps(data))
                        .replace("__TITLE__", title))
        course, module = ex.parts[-4], ex.parts[-2]
        dest = out_dir / course / f"{module}.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")
        n += 1
        print(f"built {dest.relative_to(ROOT) if dest.is_relative_to(ROOT) else dest}")
    print(f"{n} explainer(s) built")
    return n


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    content = Path(args[0]) if args else ROOT / "content"
    out = Path(args[1]) if len(args) > 1 else ROOT / "build/explainers"
    build(content, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
