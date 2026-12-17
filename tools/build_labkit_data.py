#!/usr/bin/env python3
"""Convert Lab Kit seed specs (YAML in content/) to JSON bundled in lil-check (stdlib-only at runtime).

Usage: build_labkit_data.py          write JSON files
       build_labkit_data.py --check  fail if bundled JSON is out of date (CI)
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "labkits/lil-check/lilcheck/data"
SOURCES = {
    "w02-downloads-mess.json": "content/digital-essentials/w02-files-and-folders/m1-a-place-for-everything/files/downloads-mess-manifest.yaml",
    "w05-deliveries.json": "content/digital-essentials/w05-work-faster/m3-spreadsheets-that-count/files/deliveries-spec.yaml",
}


def render(src):
    return json.dumps(yaml.safe_load((ROOT / src).read_text()), indent=1, sort_keys=True) + "\n"


def main():
    check = "--check" in sys.argv
    stale = []
    for name, src in SOURCES.items():
        out = DATA / name
        text = render(src)
        if check:
            if not out.is_file() or out.read_text() != text:
                stale.append(name)
        else:
            out.write_text(text)
    if stale:
        print("out of date, run tools/build_labkit_data.py:", ", ".join(stale))
        return 1
    print(f"lab kit data {'checked' if check else 'written'}: {len(SOURCES)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
