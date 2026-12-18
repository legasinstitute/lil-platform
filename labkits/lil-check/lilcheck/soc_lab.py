"""Security Operations: seeds, viewer tools and checks for S1 and S2. Files go to Documents/LIL/SOC/."""
import json
import re
import subprocess
import sys
from pathlib import Path

from . import soc_data as d
from .paths import data_bytes, lil_home
from .report import Report


def soc(*parts):
    return lil_home().joinpath("SOC", *parts)


def _put(path, data, made):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return
    path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
    made.append(str(path.relative_to(soc())))


def seed_s1():
    made = []
    _put(soc("S1", "m1", "lagos-dc.jsonl"), d.lagos_dc(), made)
    _put(soc("S1", "m2", "accra-laptop-sysmon.jsonl"), d.accra_sysmon(), made)
    for name, blob in d.nbo_auth().items():
        _put(soc("S1", "m3", "nbo-portal", name), blob, made)
    acc, err = d.portal_week()
    _put(soc("S1", "m4", "portal", "access.log"), acc, made)
    _put(soc("S1", "m4", "portal", "error.log"), err, made)
    ct, si, au = d.cloud()
    _put(soc("S1", "m5", "cloudtrail.jsonl"), ct, made)
    _put(soc("S1", "m5", "entra-signins.jsonl"), si, made)
    _put(soc("S1", "m5", "m365-audit.jsonl"), au, made)
    _put(soc("S1", "m6", "vpn.csv"), d.vpn_csv(), made)
    _put(soc("S1", "m6", "indicators.csv"), d.INDICATORS, made)
    _put(soc("S1", "m6", "questions.md"), data_bytes("soc-s1-questions.md"), made)
    _put(soc("S1", "m7", "kfl-environment.md"), data_bytes("soc-s1-kfl-environment.md"), made)
    return f"{soc('S1')}: created {len(made)} files" if made else f"{soc('S1')}: files already there"


def seed_s2():
    made = []
    for name, text in d.zeek_week().items():
        _put(soc("S2", "zeek", name), text, made)
    _put(soc("S2", "pcaps", "README.txt"), "The three practice captures for S2 Mission 2 are on the course page for this kit version.\n", made)
    return f"{soc('S2')}: created {len(made)} files" if made else f"{soc('S2')}: files already there"


SEEDS = {"soc-s1": seed_s1, "soc-s2": seed_s2}


# ---------------- viewer tools ----------------
def view(path, event_id=None, contains=None, limit=50):
    shown = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            if event_id is not None and e.get("EventID") != event_id:
                continue
            if contains and contains.lower() not in line.lower():
                continue
            t = e.get("TimeCreated") or e.get("UtcTime") or e.get("eventTime") or e.get("createdDateTime") or ""
            rest = "  ".join(f"{k}={v}" for k, v in e.items() if k not in ("TimeCreated", "UtcTime", "eventTime", "createdDateTime"))
            print(f"{t}  {rest}"[:240])
            shown += 1
            if shown >= limit:
                break
    return 0


def tree(path, guid):
    procs, children = {}, {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            g = e.get("ProcessGuid")
            if e.get("EventID") == 1:
                procs[g] = e
                children.setdefault(e.get("ParentProcessGuid"), []).append(g)
            elif g:
                procs.setdefault(g + "#events", []).append(e)

    def show(g, depth):
        p = procs.get(g)
        if p:
            print("  " * depth + f"{p['UtcTime']}  {Path(p['Image'].replace(chr(92), '/')).name}  {p.get('CommandLine', '')[:120]}  [{g}]")
        for e in procs.get(g + "#events", [])[:8]:
            what = e.get("QueryName") or e.get("DestinationIp") or e.get("TargetFilename") or e.get("TargetObject") or ""
            print("  " * (depth + 1) + f"- event {e['EventID']}: {what}")
        for c in children.get(g, []):
            show(c, depth + 1)

    if guid not in procs:
        print("ProcessGuid not found as a process-creation (event 1) record.")
        return 1
    show(guid, 0)
    return 0


# ---------------- checks ----------------
def _text(*parts):
    p = soc(*parts)
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else None


def _need_text(r, parts, hint):
    t = _text(*parts)
    r.check(t is not None, f"{'/'.join(parts)} exists", hint)
    return t or ""


def _has(r, text, items, label):
    missing = [i for i, _ in items if not re.search(i, text, re.I)]
    for pat, desc in items:
        r.check(re.search(pat, text, re.I), f"{label}: {desc}", "look again at the evidence for this")
    return not missing


def s1_m1():
    r = Report("SOC S1 M1: Windows Security events")
    t = _need_text(r, ("S1", "m1", "timeline.md"), "write SOC/S1/m1/timeline.md")
    _has(r, t, [(r"198\.51\.100\.23", "attacker IP"), (r"t\.adeyemi", "compromised account"), (r"01:24", "first success time"),
                (r"4720", "account creation (4720)"), (r"svc-backup2", "new account name"), (r"4732", "added to Administrators (4732)"),
                (r"1102", "log cleared (1102)"), (r"LOS-FS01", "file server host")], "Timeline")
    return r


def s1_m2():
    r = Report("SOC S1 M2: Sysmon")
    t = _need_text(r, ("S1", "m2", "findings.md"), "write SOC/S1/m2/findings.md")
    _has(r, t, [(r"cdn-invoices\.example", "download domain"), (r"203\.0\.113\.88", "C2 / download IP"), (r"syncsvc\.exe", "dropped file"),
                (r"Run\\?\\?SyncService|SyncService", "Run key persistence"), (r"DownloadString", "decoded PowerShell"),
                (r"3F9A2C1B7E0D4A5B", "SHA256 of the dropped file"), (r"isolat", "isolation recommended")], "Findings")
    return r


def s1_m3():
    r = Report("SOC S1 M3: Linux auth and syslog")
    t = _need_text(r, ("S1", "m3", "findings.md"), "write SOC/S1/m3/findings.md")
    _has(r, t, [(r"deploy", "compromised account"), (r"203\.0\.113\.77", "source IP"), (r"2027-05-06", "compromise date"), (r"03:14", "compromise time"),
                (r"sysupd", "UID 0 user"), (r"cron", "cron persistence"), (r"authorized_keys", "SSH key persistence"), (r"dbus-update", "systemd service")], "Findings")
    return r


def s1_m4():
    r = Report("SOC S1 M4: Web server logs")
    t = _need_text(r, ("S1", "m4", "findings.md"), "write SOC/S1/m4/findings.md")
    _has(r, t, [(r"198\.51\.100\.140", "real attacker IP (X-Forwarded-For)"), (r"invoice-scan\.php", "web shell file"), (r"\.env", "environment file read"),
                (r"22:41", "upload time"), (r"yes|breach|compromis", "clear answer to management")], "Findings")
    if re.search(r"10\.40\.0\.5", t) and re.search(r"block\w*[^.\n]{0,40}10\.40\.0\.5", t, re.I):
        r.check(False, "Does not recommend blocking the load balancer", "10.40.0.5 is the load balancer; block the client IP instead")
    return r


def s1_m5():
    r = Report("SOC S1 M5: Cloud audit logs")
    t = _need_text(r, ("S1", "m5", "findings.md"), "write SOC/S1/m5/findings.md")
    _has(r, t, [(r"build-legacy", "abused IAM user"), (r"203\.0\.113\.201", "source IP"), (r"PutBucketPolicy", "bucket made public"),
                (r"CreateAccessKey", "persistence key"), (r"StopLogging", "attempt to stop logging"), (r"f\.mensah", "M365 account"),
                (r"acc-archive@mailbox\.example|forward", "forwarding inbox rule")], "Findings")
    return r


def s1_m6():
    r = Report("SOC S1 M6: DuckDB")
    sql = _need_text(r, ("S1", "m6", "answers.sql"), "save SOC/S1/m6/answers.sql with -- Q1 style comments")
    parts = re.split(r"(?im)^\s*--\s*Q?(\d+)\b.*$", sql)
    qs = {int(parts[i]): parts[i + 1].strip().rstrip(";") for i in range(1, len(parts) - 1, 2) if parts[i + 1].strip()}
    r.check(len(qs) >= 8, f"Eight answers present ({len(qs)})", "add a query under each -- Qn comment")
    try:
        import duckdb  # noqa: F401
    except ImportError:
        r.info("DuckDB Python package not found: activate your course virtual environment to let this check run your queries.")
        return r
    import duckdb
    con = duckdb.connect()
    outs = {}
    import os
    cwd = os.getcwd()
    try:
        os.chdir(soc("S1"))
        for q, text in qs.items():
            try:
                outs[q] = str(con.sql(text).fetchall())
            except Exception as e:  # noqa: BLE001
                outs[q] = f"ERROR {e}"
    finally:
        os.chdir(cwd)
    errs = [str(q) for q, o in outs.items() if o.startswith("ERROR")]
    r.check(not errs, "All queries run (from the SOC/S1 folder)", "fix queries " + ", ".join(errs) + " (paths are relative to SOC/S1)")
    r.check("s.okafor" in outs.get(3, ""), "Q3 finds the VPN login by s.okafor from an attacker IP", "join VPN data with indicators.csv")
    r.check("2027-05-01" in outs.get(8, ""), "Q8 finds the earliest attacker activity (2027-05-01)", "include the Linux SSH data")
    return r


def s1_proof():
    r = Report("SOC S1 proof: log source guide")
    root = None
    for cand in [soc("S1", "m7")] + [p.parent for p in soc().rglob("kfl-log-source-guide.md")]:
        if (cand / "kfl-log-source-guide.md").is_file():
            root = cand
            break
    if not r.check(root is not None, "kfl-log-source-guide.md found", "write it in your guide repository under SOC/"):
        return r
    g = (root / "kfl-log-source-guide.md").read_text(encoding="utf-8", errors="replace")
    sections = re.findall(r"(?m)^##\s", g)
    r.check(len(sections) >= 9, f"Overview and 8+ source sections ({len(sections)} headings)", "one ## section per log source")
    r.check(len(re.findall(r"(?is)```sql.*?```", g)) >= 8, "Example queries included", "two tested queries per source")
    r.check(re.search(r"(?i)gaps", g), "Gaps and recommendations section", "add a Gaps section")
    cov = root / "coverage.csv"
    if r.check(cov.is_file(), "coverage.csv exists", "build the technique coverage matrix"):
        ids = re.findall(r"\bT\d{4}(?:\.\d{3})?\b", cov.read_text(encoding="utf-8", errors="replace"))
        r.check(len(set(ids)) >= 20, f"20+ ATT&CK techniques ({len(set(ids))})", "add more techniques")
    r.info("Your tutor reviews accuracy and usefulness against the S1 rubric.")
    return r


def s2_text(parts, title, items):
    def check():
        r = Report(title)
        t = _need_text(r, parts, "write " + "/".join(("SOC",) + parts))
        _has(r, t, items, "Notes")
        return r
    return check


CHECKS = {
    "soc-s1-m1": s1_m1, "soc-s1-m2": s1_m2, "soc-s1-m3": s1_m3, "soc-s1-m4": s1_m4, "soc-s1-m5": s1_m5, "soc-s1-m6": s1_m6, "soc-s1-proof": s1_proof,
    "soc-s2-m1": s2_text(("S2", "m1", "notes.md"), "SOC S2 M1: Zeek logs",
                         [(r"10\.40\.12\.33|NBO-HR-03", "beaconing host among rare destinations"), (r"198\.51\.100\.199", "rare destination"),
                          (r"1[.,]?9\s*GB|1[ ,]?900[ ,]?000[ ,]?000", "largest upload (about 1.9 GB)"), (r"10\.40\.30\.5|NBO-IT-LAB01", "scanning host")]),
    "soc-s2-m3": s2_text(("S2", "m3", "results.md"), "SOC S2 M3: Beaconing",
                         [(r"10\.40\.12\.33|NBO-HR-03", "top candidate host"), (r"198\.51\.100\.199", "C2 destination"), (r"\b60\b", "about 60-second interval"),
                          (r"jitter|coefficient|cv", "regularity measure explained")]),
    "soc-s2-m4": s2_text(("S2", "m4", "results.md"), "SOC S2 M4: DNS tunnelling",
                         [(r"datalink-sync\.example", "tunnelling domain"), (r"10\.40\.15\.20|NBO-ACC-02", "source host"), (r"entropy", "entropy measured"),
                          (r"TXT", "record type share")]),
    "soc-s2-proof": s2_text(("S2", "network-investigation-note.md"), "SOC S2 proof: network investigation note",
                            [(r"(?m)^#+\s*summary", "summary section"), (r"confidence", "confidence levels"), (r"cloudsync-cdn\.example", "beacon SNI"),
                             (r"CHG-1042|authori[sz]ed scan", "scanner explained by change ticket"), (r"(?m)^#+\s*timeline", "timeline"),
                             (r"(?m)^#+\s*indicators", "indicators table"), (r"(?m)^#+\s*recommend", "recommendations")]),
}
