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
    "tools.json": "labkits/tools.yaml",
    "os-w01-audit-key.json": "content/online-safety/w01-accounts/m1-how-passwords-are-stolen/files/password-audit-key.yaml",
    "os-w02-emails.json": "content/online-safety/w02-scams/m1-anatomy-of-a-phishing-email/files/phishing-emails.yaml",
    "os-w02-messages.json": "content/online-safety/w02-scams/m2-sms-and-whatsapp-scams/files/messages.yaml",
    "w02-downloads-mess.json": "content/digital-essentials/w02-files-and-folders/m1-a-place-for-everything/files/downloads-mess-manifest.yaml",
    "w05-deliveries.json": "content/digital-essentials/w05-work-faster/m3-spreadsheets-that-count/files/deliveries-spec.yaml",
    "w04-email-lab.json": "content/digital-essentials/w04-communicate-at-work/m1-email-that-gets-answered/files/email-lab-manifest.yaml",
    "w04-messages.json": "content/digital-essentials/w04-communicate-at-work/m2-messages-and-channels/files/practice-messages.yaml",
    "w03-claims.json": "content/digital-essentials/w03-information-you-can-trust/m2-check-before-you-share/files/claims-pack-manifest.yaml",
}
# Templates bundled byte-for-byte (learners fill them in).
RAW = {
    "soc-s1-questions.md": "content/security-operations/s1-telemetry-and-logs/m6-sql-over-logs-with-duckdb/files/questions.md",
    "soc-s1-kfl-environment.md": "content/security-operations/s1-telemetry-and-logs/m7-log-source-map/files/kfl-environment.md",
    "os-w01-password-audit.csv": "content/online-safety/w01-accounts/m1-how-passwords-are-stolen/files/password-audit.csv",
    "os-w01-kfl-accounts.csv": "content/online-safety/w01-accounts/m2-a-password-manager/files/kfl-accounts.csv",
    "os-w01-mfa-guide-template.md": "content/online-safety/w01-accounts/m3-mfa-everywhere/files/mfa-guide-template.md",
    "os-w01-mfa-record.yaml": "content/online-safety/w01-accounts/m3-mfa-everywhere/files/mfa-record.yaml",
    "os-w02-mobile-money-cases.csv": "content/online-safety/w02-scams/m3-mobile-money-fraud/files/mobile-money-cases.csv",
    "os-w02-clicked-scenarios.csv": "content/online-safety/w02-scams/m4-if-you-clicked/files/clicked-scenarios.csv",
    "os-w02-clicked-card-template.md": "content/online-safety/w02-scams/m4-if-you-clicked/files/clicked-card-template.md",
    "os-w03-phone-checklist.yaml": "content/online-safety/w03-privacy-and-devices/m1-phone-settings-and-permissions/files/phone-checklist.yaml",
    "os-w03-browser-record.yaml": "content/online-safety/w03-privacy-and-devices/m2-browser-privacy-and-downloads/files/browser-record.yaml",
    "os-w03-scareware-demo.html": "content/online-safety/w03-privacy-and-devices/m2-browser-privacy-and-downloads/files/scareware-demo.html",
    "os-w03-social-checkup.yaml": "content/online-safety/w03-privacy-and-devices/m3-social-media-and-oversharing/files/social-checkup.yaml",
    "os-w03-practice-posts.csv": "content/online-safety/w03-privacy-and-devices/m3-social-media-and-oversharing/files/practice-posts.csv",
    "os-w04-backup-record.yaml": "content/online-safety/w04-recovery-and-helping-others/m1-backups-and-updates/files/backup-record.yaml",
    "os-w04-recovery-sheet-template.md": "content/online-safety/w04-recovery-and-helping-others/m2-lost-phone-hacked-account/files/recovery-sheet-template.md",
    "os-w04-consent-note.md": "content/online-safety/w04-recovery-and-helping-others/m3-teach-safety/files/consent-note.md",
    "os-w04-safety-assessment.yaml": "content/online-safety/w04-recovery-and-helping-others/m3-teach-safety/files/safety-assessment.yaml",
    "os-w04-safety-plan-template.md": "content/online-safety/w04-recovery-and-helping-others/m3-teach-safety/files/safety-plan-template.md",
    "w01-laptop-checklist.md": "content/digital-essentials/w01-your-computer/m1-meet-your-laptop/files/kfl-laptop-checklist.en.md",
    "w01-settings-record.md": "content/digital-essentials/w01-your-computer/m3-settings-that-matter/files/kfl-settings-record.en.md",
    "w03-research-log.csv": "content/digital-essentials/w03-information-you-can-trust/m1-search-like-a-professional/files/research-log-template.csv",
    "w04-minutes-template.md": "content/digital-essentials/w04-communicate-at-work/m3-run-an-online-meeting/files/minutes-template.md",
    "w06-security-baseline.yaml": "content/digital-essentials/w06-your-lil-workstation/m2-lock-it-down/files/security-baseline.yaml",
    "w06-build-record.md": "content/digital-essentials/w06-your-lil-workstation/m3-handover-and-proof/files/build-record.md",
}


# Computing Core: every lab file is bundled as cc-<week>-<name>; YAML specs also as JSON.
CC = "content/computing-core"


def cc_files():
    out = {}
    for f in sorted((ROOT / CC).glob("*/*/files/*")):
        rel = f.relative_to(ROOT)
        key = f"cc-{f.parts[-4][:3]}-{f.name}"
        out[key] = str(rel)
    return out


def render(src):
    return json.dumps(yaml.safe_load((ROOT / src).read_text()), indent=1, sort_keys=True) + "\n"


def main():
    check = "--check" in sys.argv
    stale = []
    raw = {**RAW, **cc_files()}
    json_src = {**SOURCES, **{k.rsplit(".", 1)[0] + ".json": v for k, v in cc_files().items() if k.endswith(".yaml")}}
    jobs = [(n, render(s)) for n, s in json_src.items()] + [(n, (ROOT / s).read_text()) for n, s in raw.items()]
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
