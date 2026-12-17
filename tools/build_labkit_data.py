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
    "w04-email-lab.json": "content/digital-essentials/w04-communicate-at-work/m1-email-that-gets-answered/files/email-lab-manifest.yaml",
    "w04-messages.json": "content/digital-essentials/w04-communicate-at-work/m2-messages-and-channels/files/practice-messages.yaml",
    "w03-claims.json": "content/digital-essentials/w03-information-you-can-trust/m2-check-before-you-share/files/claims-pack-manifest.yaml",
}
# Templates bundled byte-for-byte (learners fill them in).
RAW = {
    "w01-laptop-checklist.md": "content/digital-essentials/w01-your-computer/m1-meet-your-laptop/files/kfl-laptop-checklist.en.md",
    "w01-settings-record.md": "content/digital-essentials/w01-your-computer/m3-settings-that-matter/files/kfl-settings-record.en.md",
    "w03-research-log.csv": "content/digital-essentials/w03-information-you-can-trust/m1-search-like-a-professional/files/research-log-template.csv",
    "w04-minutes-template.md": "content/digital-essentials/w04-communicate-at-work/m3-run-an-online-meeting/files/minutes-template.md",
    "w06-security-baseline.yaml": "content/digital-essentials/w06-your-lil-workstation/m2-lock-it-down/files/security-baseline.yaml",
    "w06-build-record.md": "content/digital-essentials/w06-your-lil-workstation/m3-handover-and-proof/files/build-record.md",
}


def render(src):
    return json.dumps(yaml.safe_load((ROOT / src).read_text()), indent=1, sort_keys=True) + "\n"


def main():
    check = "--check" in sys.argv
    stale = []
    jobs = [(n, render(s)) for n, s in SOURCES.items()] + [(n, (ROOT / s).read_text()) for n, s in RAW.items()]
    for name, text in jobs:
        out = DATA / name
        if check:
            if not out.is_file() or out.read_text() != text:
                stale.append(name)
        else:
            out.write_text(text)
    if stale:
        print("out of date, run tools/build_labkit_data.py:", ", ".join(stale))
        return 1
    print(f"lab kit data {'checked' if check else 'written'}: {len(jobs)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
