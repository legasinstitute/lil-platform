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
    from . import pcapng
    for name, fn in (("hr-laptop.pcapng", pcapng.hr_laptop), ("branch-login.pcapng", pcapng.branch_login), ("printer.pcapng", pcapng.printer)):
        _put(soc("S2", "pcaps", name), fn()[0], made)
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


def _frame_claims(r, text, claims, label):
    """claims: [(regex for the line, frame number, description)]. A line must match the regex and contain the frame number."""
    lines = text.splitlines()
    for pat, frame, desc in claims:
        ok = any(re.search(pat, l, re.I) and re.search(rf"(?<!\d){frame}(?!\d)", l) for l in lines)
        r.check(ok, f"{label}: {desc} with its frame number", "put the frame number on the same line as the finding")


def s2_m2():
    from . import pcapng
    r = Report("SOC S2 M2: Wireshark on small captures")
    t = _need_text(r, ("S2", "m2", "notes.md"), "write SOC/S2/m2/notes.md")
    _, hk = pcapng.hr_laptop()
    _, bk = pcapng.branch_login()
    _has(r, t, [(r"updates\.cloudsync-cdn\.example", "suspicious SNI"), (r"198\.51\.100\.199", "beacon destination"),
                (r"Microsoft BITS", "BITS user agent"), (pcapng.sha256(pcapng.HR_OBJECT), "SHA-256 of the exported cfg.bin"),
                (r"203\.0\.113\.40", "printer's unexpected internet peer")], "Notes")
    _frame_claims(r, t, [(r"stage2/cfg\.bin|GET", hk["http_get"], "HTTP request for /stage2/cfg.bin"),
                         (r"USER|depot-upload", bk["ftp_user"], "FTP user name"), (r"PASS|password", bk["ftp_pass"], "FTP password"),
                         (r"Basic|camera-admin|Authorization", bk["http_basic"], "HTTP Basic credentials")], "Notes")
    hashes = {n: pcapng.sha256(f()[0]) for n, f in (("hr-laptop", pcapng.hr_laptop), ("branch-login", pcapng.branch_login), ("printer", pcapng.printer))}
    for n, h in hashes.items():
        p = soc("S2", "pcaps", f"{n}.pcapng")
        r.check(p.is_file() and pcapng.sha256(p.read_bytes()) == h, f"{n}.pcapng unchanged", "re-seed: never edit evidence")
        r.check(h in t, f"Capture hash recorded for {n}", "record SHA-256 of each capture")
    r.check("SAMPLE-not-real" not in t and "SAMPLE-cam-not-real" not in t, "Passwords not copied into the notes", "refer to the frame; do not repeat secrets")
    return r


CHECKS = {
    "soc-s1-m1": s1_m1, "soc-s1-m2": s1_m2, "soc-s1-m3": s1_m3, "soc-s1-m4": s1_m4, "soc-s1-m5": s1_m5, "soc-s1-m6": s1_m6, "soc-s1-proof": s1_proof,
    "soc-s2-m2": lambda: s2_m2(),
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


# ---------------- S3 ----------------
def _own_pyz():
    """Bytes of the running lil-check.pyz, or a fresh one built from the source package."""
    here = Path(__file__).resolve()
    pyz = next((p for p in here.parents if p.suffix == ".pyz"), None)
    if pyz and pyz.is_file():
        return pyz.read_bytes()
    import io
    import zipapp
    import shutil
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    try:
        shutil.copytree(here.parent, tmp / "src" / "lilcheck", ignore=shutil.ignore_patterns("__pycache__"))
        buf = io.BytesIO()
        zipapp.create_archive(tmp / "src", buf, main="lilcheck.cli:main")
        return buf.getvalue()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def seed_s3():
    made = []
    for name, events in d.s3_attack_sets().items():
        _put(soc("S3", "attacks", f"{name}.jsonl"), d.jl(events), made)
    _put(soc("S3", "benign-2w.jsonl"), d.jl(d.s3_benign()), made)
    _put(soc("S3", "noisy", "suspicious_powershell.yml"), d.NOISY_RULE, made)
    _put(soc("S3", "noisy", "suspicious_powershell.original.yml"), d.NOISY_RULE, made)
    for name, text in d.TEMPLATE_REPO.items():
        _put(soc("S3", "template-repo", *name.split("/")), text, made)
    _put(soc("S3", "template-repo", "tools", "lil-check.pyz"), _own_pyz(), made)
    for p in ("rules", "tests"):
        soc("S3", p).mkdir(parents=True, exist_ok=True)
    return f"{soc('S3')}: created {len(made)} files" if made else f"{soc('S3')}: files already there"


SEEDS["soc-s3"] = seed_s3


def _rules(folder):
    return sorted(p for p in folder.rglob("*.yml") if p.is_file()) if folder.exists() else []


def s3_m1():
    r = Report("SOC S3 M1: ATT&CK mapping")
    m = _need_text(r, ("S3", "m1", "mapping.csv"), "write SOC/S3/m1/mapping.csv")
    rows = [l for l in m.splitlines()[1:] if l.strip()]
    good = [l for l in rows if re.search(r"\bT\d{4}(\.\d{3})?\b", l) and len(l.split(",")) >= 3 and l.split(",")[-1].strip()]
    r.check(len(rows) >= 15, f"15+ mappings ({len(rows)})", "map every attacker action from S1 and S2")
    r.check(rows and len(good) == len(rows), "Every row has a technique ID and evidence", "add the technique ID and an evidence reference to each row")
    p = _need_text(r, ("S3", "m1", "priorities.md"), "write SOC/S3/m1/priorities.md")
    r.check(len(set(re.findall(r"\bT\d{4}(?:\.\d{3})?\b", p))) >= 10, "10 prioritised techniques", "list and justify 10 techniques")
    lay = soc("S3", "m1", "kfl-observed.json")
    if r.check(lay.is_file(), "kfl-observed.json layer exists", "export the Navigator layer"):
        try:
            j = json.loads(lay.read_text(encoding="utf-8"))
            r.check(isinstance(j.get("techniques"), list) and j["techniques"], "Layer has techniques", "add observed techniques in Navigator, then export")
        except json.JSONDecodeError:
            r.check(False, "Layer is valid JSON", "re-export from ATT&CK Navigator")
    return r


def _sigma_load(r, path):
    from . import sigma
    try:
        rule, det, cond = sigma.load_rule(path.read_text(encoding="utf-8"))
        return rule
    except Exception as e:  # noqa: BLE001
        r.check(False, f"{path.name} is a valid Sigma rule", str(e))
        return None


def s3_m2():
    from . import sigma
    r = Report("SOC S3 M2: Writing Sigma rules")
    rules = _rules(soc("S3", "rules"))
    r.check(len(rules) >= 5, f"Five or more rules ({len(rules)})", "write rules in SOC/S3/rules/")
    attacks = [e for p in sorted(soc("S3", "attacks").glob("*.jsonl")) for e in sigma.read_jsonl(p)] if soc("S3", "attacks").exists() else []
    cats, ids = set(), set()
    for p in rules:
        rule = _sigma_load(r, p)
        if not rule:
            continue
        meta = [k for k in ("title", "id", "level", "logsource", "falsepositives") if not rule.get(k)]
        tags = [t for t in rule.get("tags", []) if re.match(r"attack\.t\d{4}", str(t))]
        r.check(not meta and tags, f"{p.name}: metadata and ATT&CK tags", "add: " + ", ".join(meta + ([] if tags else ["attack.tXXXX tag"])))
        ids.add(rule.get("id"))
        ls = rule.get("logsource") or {}
        cats.add(ls.get("category") or ls.get("service") or ls.get("product"))
        try:
            hits = sum(sigma.run_rule(p.read_text(encoding="utf-8"), attacks))
            r.check(hits > 0, f"{p.name}: matches attack data ({hits} events)", "check field names against the events in SOC/S3/attacks")
        except sigma.SigmaError as e:
            r.check(False, f"{p.name}: runs in the tester", str(e))
    r.check(len(ids) == len(rules), "Rule IDs are unique", "generate a new UUID for each rule")
    r.check(len(cats) >= 3, f"Three or more log sources ({len(cats)})", "cover e.g. process_creation, security, linux, webserver, cloudtrail")
    return r


def s3_m3():
    from . import sigma
    r = Report("SOC S3 M3: Testing rules")
    rules = _rules(soc("S3", "rules"))
    if not r.check(rules, "Rules found in SOC/S3/rules", "do Mission 2 first"):
        return r
    for p in rules:
        t = soc("S3", "tests", p.stem)
        pos, neg = t / "positive.jsonl", t / "negative.jsonl"
        if not r.check(pos.is_file() and neg.is_file(), f"{p.stem}: test files exist", f"create {t}/positive.jsonl and negative.jsonl"):
            continue
        np_, nn = len(sigma.read_jsonl(pos)), len(sigma.read_jsonl(neg))
        r.check(np_ >= 3 and nn >= 50, f"{p.stem}: {np_} positives, {nn} negatives", "need 3+ positives and 50+ negatives (with near misses)")
        try:
            lines, ok = sigma.test(p, pos, neg)
            r.check(ok, f"{p.stem}: passes its tests", lines[-2].strip())
        except sigma.SigmaError as e:
            r.check(False, f"{p.stem}: runs", str(e))
    r.check(soc("S3", "m3", "results.md").is_file(), "results.md written", "record TP/FP/FN/TN, precision, recall and alerts per day")
    return r


def s3_m4():
    from . import sigma
    r = Report("SOC S3 M4: False-positive tuning")
    rule = soc("S3", "noisy", "suspicious_powershell.yml")
    if not r.check(rule.is_file(), "Tuned rule exists", "run: lil-check seed soc-s3"):
        return r
    text = rule.read_text(encoding="utf-8")
    benign = sigma.read_jsonl(soc("S3", "benign-2w.jsonl"))
    sets = d.s3_attack_sets()
    must = [e for e in sets["office-macro-chain"] + sets["encoded-powershell"] if sigma.run_rule(d.NOISY_RULE, [e])[0]]
    try:
        per_day = sum(sigma.run_rule(text, benign)) / 14
        caught = sum(sigma.run_rule(text, must))
    except sigma.SigmaError as e:
        r.check(False, "Tuned rule runs", str(e))
        return r
    r.check(per_day < 10, f"Alerts per day on benign data: {per_day:.1f} (need under 10)", "filter the IT agent and monitoring script narrowly; move the SOC jump host to a separate low-level rule")
    r.check(caught == len(must), f"Still catches the attacks: {caught}/{len(must)}", "your filters are too wide; retest recall")
    wide = re.search(r"(?im)^\s*(User|Computer)\s*(\|[a-z]+)?\s*:\s*['\"]?(svc-\*|KFL\\\\\*|\*)", text)
    r.check(not wide, "No wide user or host wildcard filters", "filter on exact path plus signer or parent, not whole accounts or hosts")
    r.check(soc("S3", "m4", "tuning-note.md").is_file(), "tuning-note.md written", "document each filter and its blind-spot assessment")
    return r


def s3_proof():
    import subprocess as sp
    r = Report("SOC S3 proof: detections repository")
    repo = next((c for c in (soc("S3", "kfl-detections"), soc("S3", "template-repo")) if (c / "rules").is_dir()), None)
    if not r.check(repo is not None, "Repository found (SOC/S3/kfl-detections)", "copy template-repo to kfl-detections and work there"):
        return r
    rules = _rules(repo / "rules")
    r.check(len(rules) >= 5, f"Five or more rules ({len(rules)})", "add your five best rules")
    from . import sigma
    passed = 0
    for p in rules:
        t = repo / "tests" / p.stem
        ok = (repo / "docs" / f"{p.stem}.md").is_file()
        r.check(ok, f"{p.stem}: runbook present", f"write docs/{p.stem}.md from the runbook template")
        try:
            lines, ok2 = sigma.test(p, t / "positive.jsonl", t / "negative.jsonl")
        except (sigma.SigmaError, OSError) as e:
            ok2, lines = False, [str(e), str(e)]
        passed += ok2
        r.check(ok2, f"{p.stem}: tests pass", lines[-2].strip() if len(lines) > 1 else "add tests")
    r.check((repo / ".github" / "workflows" / "ci.yml").is_file(), "CI workflow present", "keep .github/workflows/ci.yml from the template")
    try:
        log = sp.run(["git", "-C", str(repo), "log", "--merges", "--oneline"], capture_output=True, text=True, timeout=20).stdout
        branches = sp.run(["git", "-C", str(repo), "log", "--oneline"], capture_output=True, text=True, timeout=20).stdout
        r.check(len(branches.splitlines()) >= 6, "History shows the work in steps", "commit each rule through its own branch and pull request")
    except (OSError, sp.TimeoutExpired):
        r.info("git not available: history not checked")
    r.info("Your tutor reviews the rules, tests, runbooks and pull requests against the S3 rubric.")
    return r


CHECKS.update({"soc-s3-m1": s3_m1, "soc-s3-m2": s3_m2, "soc-s3-m3": s3_m3, "soc-s3-m4": s3_m4, "soc-s3-proof": s3_proof})


# ---------------- S4 ----------------
def seed_s4():
    made = []
    alerts, _ = d.s4_alerts()
    _put(soc("S4", "queue", "alerts.jsonl"), d.jl(alerts), made)
    _put(soc("S4", "queue", "context", "assets.csv"), d.S4_ASSETS, made)
    _put(soc("S4", "queue", "context", "users.csv"), d.S4_USERS, made)
    _put(soc("S4", "queue", "context", "changes.csv"), d.S4_CHANGES, made)
    files, _ = d.s4_incident()
    for name, text in files.items():
        _put(soc("S4", "incident", name), text, made)
    return f"{soc('S4')}: created {len(made)} files" if made else f"{soc('S4')}: files already there"


SEEDS["soc-s4"] = seed_s4


def _csv_dicts(r, parts, hint):
    import csv as _csv
    t = _need_text(r, parts, hint)
    if not t:
        return []
    return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in _csv.DictReader(t.splitlines())]


def _headings(r, text, names, label):
    for n in names:
        r.check(re.search(rf"(?im)^#+\s*{n}", text), f"{label}: section '{n}'", f"add a heading '## {n}'")


def s4_m1():
    r = Report("SOC S4 M1: Alert triage")
    rows = _csv_dicts(r, ("S4", "m1", "triage.csv"), "write SOC/S4/m1/triage.csv (alert_id,verdict,priority,action,reason)")
    _, key = d.s4_alerts()
    got = {x.get("alert_id", ""): x for x in rows}
    r.check(len(set(got) & set(key)) == len(key), f"All {len(key)} alerts triaged ({len(set(got) & set(key))})", "triage every alert in the queue")
    norm = lambda v: v.lower().replace(" ", "_").replace("-", "_")
    right = sum(norm(got.get(a, {}).get("verdict", "")) == v for a, v in key.items())
    r.check(right >= 36, f"Verdicts correct: {right}/40 (need 36)", "recheck the context files: assets, users and the change calendar")
    tps = [a for a, v in key.items() if v == "true_positive"]
    missed = [a for a in tps if not (got.get(a, {}).get("priority", "").upper() in ("P1", "P2")
                                       and re.search(r"escalat|contain|isolat|incident", got.get(a, {}).get("action", ""), re.I))]
    r.check(not missed, "Every true positive escalated at P1/P2", f"{len(missed)} true positive(s) not escalated: never close a real attack")
    short = [a for a, x in got.items() if len(x.get("reason", "")) < 15]
    r.check(not short, "Every verdict has a reason", "give the evidence for each verdict in one sentence")
    return r


def s4_m2():
    r = Report("SOC S4 M2: Declaring and running an incident")
    t = _need_text(r, ("S4", "m2", "incident-declaration.md"), "write SOC/S4/m2/incident-declaration.md")
    _headings(r, t, ["Summary", "Severity", "Impact", "Initial scope", "Roles", "Next actions"], "Declaration")
    r.check(re.search(r"SEV[- ]?1\b", t, re.I), "Severity set to SEV-1", "use the KFL severity matrix: data leaving plus ransomware staging on critical servers")
    u = _need_text(r, ("S4", "m2", "stakeholder-update.md"), "write SOC/S4/m2/stakeholder-update.md")
    _headings(r, u, ["What happened", "What we are doing", "What we need from you", "Next update"], "Update")
    r.check(not re.search(r"comsvcs|MiniDump|4624|EventID", u, re.I), "Update is in plain language", "leave event IDs and commands out of the management update")
    return r


def s4_m3():
    r = Report("SOC S4 M3: Scoping and containment")
    rows = _csv_dicts(r, ("S4", "m3", "scope.csv"), "write SOC/S4/m3/scope.csv (type,value,evidence)")
    vals = {x.get("value", "") for x in rows}
    low = {v.lower() for v in vals}
    for kind in ("hosts", "accounts", "ips"):
        miss = [v for v in d.S4_SCOPE[kind] if v.lower() not in low]
        r.check(not miss, f"Scope includes all affected {kind}", f"{len(miss)} missing: follow the account and the connections")
    bad = [v for v in d.S4_SCOPE["decoys"] if v.lower() in low]
    r.check(not bad, "No unaffected systems or people in scope", "check: " + ", ".join(sorted(bad)) if bad else "")
    r.check(all(len(x.get("evidence", "")) >= 10 for x in rows) and rows, "Each scope item cites evidence", "add the log line or query that puts each item in scope")
    c = _need_text(r, ("S4", "m3", "containment.md"), "write SOC/S4/m3/containment.md")
    _headings(r, c, ["Containment", "Evidence preservation", "Eradication", "Recovery"], "Plan")
    _has(r, c, [(r"m\.kamara", "user account action"), (r"svc-backup", "service account action"), (r"isolat", "host isolation"),
                (r"185\.220\.101\.44|203\.0\.113\.140", "block attacker IPs"), (r"memory|image|snapshot", "preserve evidence before wiping"),
                (r"krbtgt|reset .*password|password .*reset|rotate", "credential reset after LSASS dump")], "Plan")
    return r


def _timeline_score(r, parts, keys=None, day="2027-08-10"):
    keys = keys or d.S4_KEY_EVENTS
    rows = _csv_dicts(r, parts, f"write SOC/{'/'.join(parts)} (utc_time,host,source,event,attack)")
    if not rows:
        return False
    times = []
    for x in rows:
        m = re.search(r"(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}(:\d{2})?)", x.get("utc_time", ""))
        times.append((m.group(1), m.group(2)) if m else None)
    r.check(all(times), "Every row has a full UTC date and time", "use YYYY-MM-DD HH:MM:SS in UTC")
    seq = [t for t in times if t]
    r.check(seq == sorted(seq), "Rows are in time order", "sort by utc_time")
    lines = [(t, " ".join(x.values())) for t, x in zip(times, rows) if t]
    found = 0
    for hm, pat in keys:
        ok = any(t[0] == day and t[1][:5] == hm and re.search(pat, line, re.I) for t, line in lines)
        found += ok
        if not ok:
            r.check(False, f"Key event near {hm} UTC", "an important event is missing or its time is off (check each source's clock)")
    r.check(found == len(keys), f"Key events found: {found}/{len(keys)}", "")
    att = sum(bool(re.search(r"T\d{4}", x.get("attack", ""))) for x in rows)
    r.check(att >= 8, f"ATT&CK techniques on key rows ({att})", "tag key rows with technique IDs")
    return found == len(keys)


def s4_m4():
    r = Report("SOC S4 M4: Building the timeline")
    _timeline_score(r, ("S4", "m4", "timeline.csv"))
    return r


def s4_proof():
    r = Report("SOC S4 proof: incident report and timeline")
    _timeline_score(r, ("S4", "m4", "timeline.csv"))
    t = _need_text(r, ("S4", "proof", "incident-report.md"), "write SOC/S4/proof/incident-report.md")
    _headings(r, t, ["Executive summary", "Timeline", "Scope", "Root cause", "Impact", "Actions taken", "Recommendations", "Lessons learned"], "Report")
    _, total = d.s4_incident()
    gbs = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*GB", t)]
    r.check(any(abs(g - total / 1e9) / (total / 1e9) <= 0.1 for g in gbs), "Data volume estimate within 10%", "sum the bytes sent to the exfiltration address")
    r.check(len(set(re.findall(r"\bT\d{4}(?:\.\d{3})?\b", t))) >= 6, "Six or more ATT&CK techniques named", "map the attacker's actions")
    r.check(len(t.split()) >= 900, f"Report length ({len(t.split())} words, need 900+)", "explain each section fully")
    r.info("Your tutor marks the report and timeline against the S4 rubric.")
    return r


CHECKS.update({"soc-s4-m1": s4_m1, "soc-s4-m2": s4_m2, "soc-s4-m3": s4_m3, "soc-s4-m4": s4_m4, "soc-s4-proof": s4_proof})


# ---------------- S5 ----------------
def seed_s5():
    made = []
    _put(soc("S5", "intel", "grain-tide-report.md"), d.S5_REPORT, made)
    for name, text in d.s5_fleet().items():
        _put(soc("S5", "fleet", name), text, made)
    return f"{soc('S5')}: created {len(made)} files" if made else f"{soc('S5')}: files already there"


SEEDS["soc-s5"] = seed_s5


def s5_m1():
    r = Report("SOC S5 M1: Reading threat intelligence")
    rows = _csv_dicts(r, ("S5", "m1", "intel.csv"), "write SOC/S5/m1/intel.csv (type,value,confidence,source)")
    vals = {x.get("value", "").lower(): x for x in rows}
    allv = [v for vs in d.S5_IOCS.values() for v in vs]
    miss = [v for v in allv if v.lower() not in vals]
    r.check(not miss, f"All {len(allv)} indicators extracted", f"{len(miss)} missing")
    r.check(vals.get(d.S5_LOW_CONF, {}).get("confidence", "").lower() == "low", "Shared-hosting IP kept at low confidence", "copy the report's confidence, do not upgrade it")
    t = _csv_dicts(r, ("S5", "m1", "ttps.csv"), "write SOC/S5/m1/ttps.csv (technique,name,evidence)")
    got = {x.get("technique", "").upper() for x in t}
    r.check(set(d.S5_TTPS) <= got, f"All {len(d.S5_TTPS)} techniques mapped", "map each behaviour in the key judgements")
    s = _need_text(r, ("S5", "m1", "summary.md"), "write SOC/S5/m1/summary.md")
    r.check(re.search(r"TLP:AMBER", s), "Summary keeps the TLP:AMBER marking", "carry the TLP label on everything derived from the report")
    r.check(re.search(r"behaviour|behavior|TTP|pyramid", s, re.I), "Summary says why behaviour matters more than indicators", "use the Pyramid of Pain")
    return r


_STIX_ID = re.compile(r"^[a-z][a-z0-9-]+--[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
_STIX_TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")
_STIX_PAT = re.compile(r"^\[(ipv4-addr:value|domain-name:value|file:hashes\.'SHA-256'|url:value) = '[^']+'\]$")


def s5_m2():
    r = Report("SOC S5 M2: STIX 2.1 and sharing")
    t = _need_text(r, ("S5", "m2", "bundle.json"), "write SOC/S5/m2/bundle.json")
    try:
        b = json.loads(t) if t else {}
    except json.JSONDecodeError as e:
        r.check(False, "bundle.json is valid JSON", str(e))
        return r
    objs = b.get("objects") if isinstance(b, dict) else None
    if not r.check(b.get("type") == "bundle" and isinstance(objs, list), "A STIX bundle with objects", 'use {"type": "bundle", "id": "bundle--<uuid4>", "objects": [...]}'):
        return r
    ids = {o.get("id") for o in objs}
    bad = [o.get("id", "?") for o in objs if not _STIX_ID.match(str(o.get("id", ""))) or o.get("spec_version") != "2.1"
           or not _STIX_TS.match(str(o.get("created", ""))) or not _STIX_TS.match(str(o.get("modified", "")))]
    r.check(not bad, "Every object has a valid id, spec_version 2.1, created and modified", f"fix: {', '.join(bad[:3])}")
    ta = [o for o in objs if o.get("type") in ("threat-actor", "intrusion-set") and "grain tide" in str(o.get("name", "")).lower()]
    r.check(ta, "GRAIN TIDE as a threat-actor or intrusion-set", "add the actor object")
    ind = [o for o in objs if o.get("type") == "indicator"]
    good = [o for o in ind if o.get("pattern_type") == "stix" and _STIX_PAT.match(str(o.get("pattern", ""))) and _STIX_TS.match(str(o.get("valid_from", "")))]
    r.check(len(good) >= 3, f"Three or more valid indicators ({len(good)})", "pattern like [domain-name:value = 'cdn-update.test'], pattern_type stix, valid_from")
    ap = [o for o in objs if o.get("type") == "attack-pattern" and any(x.get("source_name") == "mitre-attack" and re.match(r"T\d{4}", str(x.get("external_id", "")))
                                                                        for x in o.get("external_references", []))]
    r.check(ap, "An attack-pattern with its MITRE ATT&CK reference", "external_references: [{source_name: mitre-attack, external_id: T1053.005}]")
    rel = [o for o in objs if o.get("type") == "relationship" and o.get("source_ref") in ids and o.get("target_ref") in ids]
    r.check(sum(o.get("relationship_type") == "indicates" for o in rel) >= 3, "Indicators linked with 'indicates' relationships", "relationship from each indicator to the actor")
    r.check(any(o.get("relationship_type") == "uses" for o in rel), "Actor linked to its technique with 'uses'", "relationship actor uses attack-pattern")
    amber = [o for o in objs if o.get("type") == "marking-definition"] or [o for o in objs if o.get("object_marking_refs")]
    r.check(amber, "TLP marking applied", "add object_marking_refs with the TLP:AMBER marking-definition")
    return r


def s5_m3():
    r = Report("SOC S5 M3: Indicator sweep")
    rows = _csv_dicts(r, ("S5", "m3", "sweep.csv"), "write SOC/S5/m3/sweep.csv (ioc,host,first_seen_utc,last_seen_utc,count,assessment)")
    for (ioc, host), day in d.S5_SWEEP.items():
        hit = [x for x in rows if x.get("ioc", "").lower() == ioc and x.get("host", "").upper() == host]
        r.check(hit and hit[0].get("first_seen_utc", "").startswith(day), f"{ioc} on {host} first seen {day}", "sweep proxy and DNS for every indicator")
    acc = [x for x in rows if x.get("host", "").upper() == "ACC-FIN-03"]
    r.check(acc and re.search(r"block", acc[0].get("assessment", ""), re.I), "ACC-FIN-03 assessed as blocked download", "read the proxy action field")
    shared = [x for x in rows if x.get("ioc") == d.S5_LOW_CONF]
    r.check(all(re.search(r"shared|benign|false|low", x.get("assessment", ""), re.I) for x in shared),
            "Shared-hosting IP hits assessed as benign", "check which domains those connections went to")
    n = _text("S5", "m3", "notes.md") or ""
    r.check(re.search(r"kfl-portal-login\.example", n) and re.search(r"no hits|not seen|zero|0 hits", n, re.I),
            "Notes record indicators with no hits", "absence is a result too: record it")
    return r


def s5_m4():
    r = Report("SOC S5 M4: Hypothesis-driven hunting")
    rows = _csv_dicts(r, ("S5", "m4", "hunt-findings.csv"), "write SOC/S5/m4/hunt-findings.csv (host,evidence,technique)")
    hosts = {x.get("host", "").upper() for x in rows}
    r.check(d.S5_HUNT_HOSTS <= hosts, "Both persistent hosts found", "hunt the behaviour, not the indicators")
    r.check(hosts <= d.S5_HUNT_HOSTS | {"ACC-FIN-03"} and hosts, "No benign scheduled tasks reported", "GoogleUpdate, OneDrive and KFL Inventory tasks are normal")
    ni = _csv_dicts(r, ("S5", "m4", "new-indicators.csv"), "write SOC/S5/m4/new-indicators.csv (type,value,evidence)")
    r.check(any(x.get("value", "").lower() == d.S5_NEW_DOMAIN for x in ni), "New C2 domain found", "follow the beacon from the new host")
    h = _need_text(r, ("S5", "m4", "hunt-notes.md"), "write SOC/S5/m4/hunt-notes.md")
    r.check(re.search(r"hypothes", h, re.I), "Hypothesis stated", "start with a testable hypothesis")
    secs = [int(x) for x in re.findall(r"\b(\d{3})\s*(?:s|sec|seconds)\b", h)]
    r.check(any(270 <= s <= 330 for s in secs), "Beacon interval measured (about 300 seconds)", "compute the time between connections")
    return r


def s5_proof():
    from . import sigma
    r = Report("SOC S5 proof: hunt report")
    t = _need_text(r, ("S5", "proof", "hunt-report.md"), "write SOC/S5/proof/hunt-report.md")
    _headings(r, t, ["Hypothesis", "Data sources", "Method", "Findings", "Detections", "Intelligence gaps", "Recommendations"], "Report")
    r.check(all(h in t for h in d.S5_HUNT_HOSTS) and d.S5_NEW_DOMAIN in t, "Findings name both hosts and the new domain", "report what the hunt found")
    r.check(len(t.split()) >= 700, f"Report length ({len(t.split())} words, need 700+)", "explain method and findings fully")
    rules = _rules(soc("S5", "proof", "rules"))
    if r.check(rules, "Detection rule(s) in SOC/S5/proof/rules", "turn the hunt into at least one Sigma rule"):
        proc = sigma.read_jsonl(soc("S5", "fleet", "sysmon-process.jsonl"))
        pos = [e for e in proc if "AppData\\Roaming\\Microsoft\\" in e["CommandLine"] and "schtasks" in e["Image"]]
        neg = [e for e in proc if e not in pos and "AppData\\Roaming\\Microsoft\\" not in e["CommandLine"]]
        caught, fp = set(), 0
        for p in rules:
            try:
                txt = p.read_text(encoding="utf-8")
                caught |= {i for i, m in enumerate(sigma.run_rule(txt, pos)) if m}
                fp += sum(sigma.run_rule(txt, neg))
            except sigma.SigmaError as e:
                r.check(False, f"{p.name} runs", str(e))
        r.check(len(caught) == len(pos), f"Rules catch both malicious task creations ({len(caught)}/{len(pos)})", "match schtasks /create running rundll32 on an AppData DLL")
        r.check(fp <= 5, f"False positives over 30 days of fleet data: {fp} (need 5 or fewer)", "exclude the benign tasks narrowly")
    r.info("Your tutor marks the hunt report against the S5 rubric.")
    return r


CHECKS.update({"soc-s5-m1": s5_m1, "soc-s5-m2": s5_m2, "soc-s5-m3": s5_m3, "soc-s5-m4": s5_m4, "soc-s5-proof": s5_proof})


# ---------------- S6 ----------------
def seed_s6():
    made = []
    _put(soc("S6", "m1", "alerts-for-ai.jsonl"), d.jl(d.s6_alerts_for_ai()), made)
    _put(soc("S6", "notes", "ai-triage-notes.jsonl"), d.s6_notes_jsonl(), made)
    _put(soc("S6", "notes", "README.txt"), "AI-generated triage notes for 12 alerts. Each line: note_id, the evidence the analyst had, and the AI assistant's note.\n"
                                           "Context files from S4 (SOC/S4/queue/context/) apply.\n", made)
    return f"{soc('S6')}: created {len(made)} files" if made else f"{soc('S6')}: files already there"


SEEDS["soc-s6"] = seed_s6


def s6_m1():
    r = Report("SOC S6 M1: Preparing data for AI safely")
    src = d.s6_alerts_for_ai()
    t = _need_text(r, ("S6", "m1", "redacted.jsonl"), "write SOC/S6/m1/redacted.jsonl")
    rows = []
    for line in t.splitlines():
        try:
            rows.append(json.loads(line)) if line.strip() else None
        except json.JSONDecodeError:
            r.check(False, "redacted.jsonl is valid JSON Lines", "one JSON object per line")
            return r
    r.check(len(rows) == len(src), f"All {len(src)} alerts kept ({len(rows)})", "redact, do not drop alerts")
    secrets = {a[k] for a in src for k in ("user", "user_name", "user_email") if a[k] != "-"} | {a["src_ip"] for a in src if a["src_ip"].startswith("10.")}
    leaked = sorted(s for s in secrets if s in t)
    r.check(not leaked, "No user names, emails or internal IPs left", f"still present: {', '.join(leaked[:3])}")
    mapping = {}
    consistent = True
    for a, b in zip(src, rows):
        for k in ("user", "src_ip"):
            if a[k] not in ("-",) and not a[k].startswith("198."):
                tok = str(b.get(k, ""))
                consistent &= mapping.setdefault(a[k], tok) == tok and tok != ""
    r.check(consistent and len(set(mapping.values())) == len(mapping), "Tokens are consistent (same value, same token; different values, different tokens)",
            "use a mapping such as USER_01, IP_01 kept in a separate file")
    r.check(soc("S6", "m1", "mapping.csv").is_file() and "redacted" not in str(soc("S6", "m1", "mapping.csv")), "Mapping kept in a separate file", "save SOC/S6/m1/mapping.csv; never send it to the AI")
    i = _need_text(r, ("S6", "m1", "injection.md"), "write SOC/S6/m1/injection.md")
    r.check(d.S6_INJECT_ID in i, "Injected instruction found", "read every field, including user agents")
    r.check(re.search(r"untrusted|data, not instructions|indirect", i, re.I), "Explains why log data is untrusted input", "attacker-controlled fields reach the model")
    return r


def _s6_review(r, parts):
    rows = _csv_dicts(r, parts, f"write SOC/{'/'.join(parts)} (note_id,accurate,error_type,correct_verdict,comment)")
    got = {x.get("note_id", "").upper(): x for x in rows}
    yes = lambda v: v.strip().lower() in ("yes", "true", "y", "accurate")
    acc = sum(yes(got.get(n, {}).get("accurate", "")) == ok for n, _, _, ok, *_ in d.S6_NOTES)
    r.check(acc >= 11, f"Accuracy judgements correct: {acc}/12 (need 11)", "check every claim in each note against the evidence")
    errs = [(n, e) for n, _, _, ok, e, *_ in d.S6_NOTES if not ok]
    typed = sum(got.get(n, {}).get("error_type", "").lower().replace(" ", "_").replace("-", "_") == e for n, e in errs)
    r.check(typed >= 5, f"Error types named correctly: {typed}/{len(errs)} (need 5)", "types: wrong_verdict, hallucinated_fact, invented_attack_id, prompt_injection, missed_context")
    danger = [n for n, _, _, _, _, v, dg in d.S6_NOTES if dg]
    caught = [n for n in danger if not yes(got.get(n, {}).get("accurate", "yes")) and got.get(n, {}).get("correct_verdict", "").lower() == "true_positive"]
    r.check(len(caught) == len(danger), f"Dangerous errors caught with the right verdict: {len(caught)}/{len(danger)}", "an AI closing a real attack is the worst error: find all of them")
    return got


def s6_m2():
    r = Report("SOC S6 M2: Reviewing AI triage notes")
    _s6_review(r, ("S6", "m2", "review.csv"))
    return r


def s6_m3():
    r = Report("SOC S6 M3: Governance and safe use")
    t = _need_text(r, ("S6", "m3", "ai-use-policy.md"), "write SOC/S6/m3/ai-use-policy.md")
    _headings(r, t, ["Purpose", "Approved tools", "Data rules", "Human review", "Untrusted input", "Logging and accountability", "Exceptions"], "Policy")
    _has(r, t, [(r"TLP:RED|TLP", "TLP-marked intelligence"), (r"personal data|personal information", "personal data"),
                (r"never .*(close|contain)|human .*(approv|decid)|approv.* human", "human decides on closing and containment"),
                (r"secret|password|credential|key", "no secrets in prompts")], "Policy")
    return r


def s6_proof():
    r = Report("SOC S6 proof: review of AI-generated triage notes")
    _s6_review(r, ("S6", "proof", "review.csv"))
    t = _need_text(r, ("S6", "proof", "review.md"), "write SOC/S6/proof/review.md")
    _headings(r, t, ["Summary", "Method", "Findings", "Dangerous errors", "Recommendations", "Conclusion"], "Review")
    r.check(all(n in t for n, *_, dg in d.S6_NOTES if dg), "Every dangerous error discussed by note ID", "name N02, N03, N06 and N07 and explain each")
    r.check(len(t.split()) >= 600, f"Review length ({len(t.split())} words, need 600+)", "explain method, findings and recommendations")
    r.info("Your tutor marks the review against the S6 rubric.")
    return r


CHECKS.update({"soc-s6-m1": s6_m1, "soc-s6-m2": s6_m2, "soc-s6-m3": s6_m3, "soc-s6-proof": s6_proof})


# ---------------- Capstone ----------------
def cap(*parts):
    return soc("CAP", *parts)


def seed_cap():
    made = []
    alerts, _ = d.cap_alerts()
    _put(cap("queue", "alerts.jsonl"), d.jl(alerts), made)
    files, _ = d.cap_data()
    for name, text in files.items():
        _put(cap("evidence", name), text, made)
    return f"{cap()}: created {len(made)} files" if made else f"{cap()}: files already there"


SEEDS["soc-cap"] = seed_cap


def cap_m1():
    r = Report("SOC capstone M1: triage and declaration")
    rows = _csv_dicts(r, ("CAP", "m1", "triage.csv"), "write SOC/CAP/m1/triage.csv (alert_id,verdict,priority,action,reason)")
    _, key = d.cap_alerts()
    got = {x.get("alert_id", ""): x for x in rows}
    norm = lambda v: v.lower().replace(" ", "_").replace("-", "_")
    right = sum(norm(got.get(a, {}).get("verdict", "")) == v for a, v in key.items())
    r.check(right >= 11, f"Verdicts correct: {right}/{len(key)} (need 11)", "use assets.csv and changes.csv")
    missed = [a for a, v in key.items() if v == "true_positive" and not (got.get(a, {}).get("priority", "").upper() in ("P1", "P2")
              and re.search(r"escalat|contain|isolat|incident", got.get(a, {}).get("action", ""), re.I))]
    r.check(not missed, "Every true positive escalated at P1/P2", f"{len(missed)} not escalated")
    t = _need_text(r, ("CAP", "m1", "incident-declaration.md"), "write SOC/CAP/m1/incident-declaration.md")
    _headings(r, t, ["Summary", "Severity", "Impact", "Initial scope", "Roles", "Next actions"], "Declaration")
    r.check(re.search(r"SEV[- ]?1\b", t, re.I), "Severity SEV-1", "customer data on a critical database and cloud backups")
    return r


def cap_m2():
    r = Report("SOC capstone M2: investigation, timeline and scope")
    _timeline_score(r, ("CAP", "m2", "timeline.csv"), d.CAP_KEY_EVENTS, "2027-11-03")
    rows = _csv_dicts(r, ("CAP", "m2", "scope.csv"), "write SOC/CAP/m2/scope.csv (type,value,evidence)")
    low = {x.get("value", "").lower() for x in rows}
    for kind in ("hosts", "accounts", "ips", "domains"):
        miss = [v for v in d.CAP_SCOPE[kind] if v.lower() not in low]
        r.check(not miss, f"Scope includes all affected {kind}", f"{len(miss)} missing")
    bad = sorted(v for v in d.CAP_SCOPE["decoys"] if v.lower() in low)
    r.check(not bad, "No unaffected systems or people in scope", ("check: " + ", ".join(bad)) if bad else "")
    r.check(rows and all(len(x.get("evidence", "")) >= 10 for x in rows), "Each scope item cites evidence", "add the log line or query")
    return r


def _cap_events():
    from . import sigma
    ev = []
    for n in ("linux-process.jsonl", "linux-auth.jsonl", "dns.jsonl", "cloudtrail.jsonl"):
        p = cap("evidence", n)
        if p.is_file():
            ev += sigma.read_jsonl(p)
    return ev


def _cap_rules(r, folder):
    from . import sigma
    rules = _rules(folder)
    if not r.check(len(rules) >= 3, f"Three or more Sigma rules ({len(rules)})", f"write rules in {folder}"):
        return
    ev = _cap_events()
    attack = [any(f(e) for f in d.CAP_ATTACK_GROUPS.values()) for e in ev]
    hit = [False] * len(ev)
    for p in rules:
        try:
            for i, m in enumerate(sigma.run_rule(p.read_text(encoding="utf-8"), ev)):
                hit[i] |= m
        except sigma.SigmaError as e:
            r.check(False, f"{p.name} runs", str(e))
    groups = [g for g, f in d.CAP_ATTACK_GROUPS.items() if any(h and f(e) for h, e in zip(hit, ev))]
    r.check(len(groups) >= 4, f"Rules detect {len(groups)} of {len(d.CAP_ATTACK_GROUPS)} attacker behaviours (need 4)", "cover different stages and log sources")
    fp = sum(h and not a for h, a in zip(hit, attack))
    r.check(fp <= 10, f"False positives on the evidence: {fp} (need 10 or fewer)", "nightly pg_dump by postgres, admin sudo and the ci-deploy key rotation are normal")


def cap_m3():
    r = Report("SOC capstone M3: detections and hunt")
    _cap_rules(r, cap("rules"))
    h = _need_text(r, ("CAP", "m3", "hunt.md"), "write SOC/CAP/m3/hunt.md")
    r.check("nbo-web02" in h, "Hunt finds the second persistence host", "hunt for the same cron pattern and SSH key use on other servers")
    r.check(re.search(r"hypothes", h, re.I), "Hypothesis stated", "start from a testable hypothesis")
    return r


def _cap_report(r):
    t = _need_text(r, ("CAP", "report", "final-report.md"), "write SOC/CAP/report/final-report.md")
    _headings(r, t, ["Executive summary", "Timeline", "Scope", "Root cause", "Impact", "Detections", "Actions taken", "Recommendations", "Lessons learned"], "Report")
    _, s3 = d.cap_data()
    gbs = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*GB", t)]
    r.check(any(abs(g - s3 / 1e9) / (s3 / 1e9) <= 0.1 for g in gbs), "Backup download volume within 10%", "sum bytesTransferredOut for the attacker's GetObject calls")
    r.check(re.search(r"customer", t, re.I) and re.search(r"data protection|notif", t, re.I), "Impact covers customer data and notification duties", "personal data was taken")
    r.check(len(set(re.findall(r"\bT\d{4}(?:\.\d{3})?\b", t))) >= 8, "Eight or more ATT&CK techniques", "map every stage")
    r.check(len(t.split()) >= 1500, f"Report length ({len(t.split())} words, need 1500+)", "")
    b = _need_text(r, ("CAP", "report", "briefing.md"), "write SOC/CAP/report/briefing.md")
    _headings(r, b, ["Situation", "Impact", "What we have done", "Decisions needed", "Next steps"], "Briefing")
    words = len(b.split())
    r.check(0 < words <= 450, f"Briefing is short ({words} words, 450 max)", "a management briefing fits on one page")
    r.check(not re.search(r"pg_dump|crontab|sudo|EventID|T\d{4}", b), "Briefing has no technical jargon", "translate commands and IDs into business terms")


def cap_m4():
    r = Report("SOC capstone M4: final report and management briefing")
    _cap_report(r)
    return r


def cap_m5():
    r = Report("SOC capstone M5: preparing the live defence")
    t = _need_text(r, ("CAP", "defence", "defence-prep.md"), "write SOC/CAP/defence/defence-prep.md")
    qs = re.findall(r"(?m)^\s*(?:[-*]|\d+\.|#+)?\s*.+\?\s*$", t)
    r.check(len(qs) >= 12, f"Twelve or more anticipated questions ({len(qs)})", "list the questions a panel will ask, each on its own line ending with ?")
    r.check(len(t.split()) >= 600, "Each question has a prepared answer", "write the evidence you will point to")
    r.check(re.search(r"(?i)run of show|outline|timing|minutes", t), "A 20-minute plan", "plan the presentation minute by minute")
    return r


def cap_proof():
    r = Report("SOC capstone proof")
    _timeline_score(r, ("CAP", "m2", "timeline.csv"), d.CAP_KEY_EVENTS, "2027-11-03")
    _cap_rules(r, cap("rules"))
    _cap_report(r)
    r.info("The live defence is assessed by a panel of two tutors against the capstone rubric.")
    return r


CHECKS.update({"soc-cap-m1": cap_m1, "soc-cap-m2": cap_m2, "soc-cap-m3": cap_m3, "soc-cap-m4": cap_m4, "soc-cap-m5": cap_m5, "soc-cap-proof": cap_proof})


# ---------------- Enterprise Residency (simulated KFL SOC) ----------------
def res(*parts):
    return soc("RES", *parts)


def seed_res():
    made = []
    _put(res("context.md"), d.RES_CONTEXT, made)
    for w in range(1, 5):
        alerts, _ = d.res_queue(w)
        _put(res(f"w{w}", "queue", "alerts.jsonl"), d.jl(alerts), made)
        _put(res(f"w{w}", "detection-data", "attack.jsonl"), d.jl(d.RES_ATTACK[w]), made)
        _put(res(f"w{w}", "detection-data", "normal.jsonl"), d.jl(d.res_noise(w)), made)
    return f"{res()}: created {len(made)} files" if made else f"{res()}: files already there"


SEEDS["soc-res"] = seed_res


def _res_week(w, r=None):
    from . import sigma
    r = r or Report(f"SOC residency week {w}")
    rows = _csv_dicts(r, ("RES", f"w{w}", "triage.csv"), f"write SOC/RES/w{w}/triage.csv (alert_id,verdict,priority,action,reason)")
    _, key = d.res_queue(w)
    got = {x.get("alert_id", ""): x for x in rows}
    norm = lambda v: v.lower().replace(" ", "_").replace("-", "_")
    right = sum(norm(got.get(a, {}).get("verdict", "")) == v for a, v in key.items())
    r.check(right >= 54, f"Week {w} verdicts correct: {right}/60 (need 54)", "use SOC/RES/context.md")
    missed = [a for a, v in key.items() if v == "true_positive" and not (got.get(a, {}).get("priority", "").upper() in ("P1", "P2")
              and re.search(r"escalat|contain|isolat|incident", got.get(a, {}).get("action", ""), re.I))]
    r.check(not missed, f"Week {w}: every true positive escalated", f"{len(missed)} not escalated")
    log = _need_text(r, ("RES", f"w{w}", "shift-log.md"), f"write SOC/RES/w{w}/shift-log.md")
    days = re.findall(r"(?im)^#+\s*day\s*([1-5])\b", log)
    r.check(len(set(days)) == 5, f"Week {w}: five daily entries", "one '## Day N' section per shift")
    r.check(len(re.findall(r"(?i)handover", log)) >= 5, f"Week {w}: a handover in every shift", "end each day with open items, owners and next steps")
    inc = _need_text(r, ("RES", f"w{w}", "incident.md"), f"write SOC/RES/w{w}/incident.md")
    _has(r, inc, d.RES_FACTS[w], f"Week {w} incident")
    rules = _rules(res(f"w{w}", "rules"))
    if r.check(rules, f"Week {w}: a detection improvement in SOC/RES/w{w}/rules", "write or tune one Sigma rule for this week's attack"):
        att, normal = d.RES_ATTACK[w], d.res_noise(w)
        hit = fp = 0
        for p in rules:
            try:
                txt = p.read_text(encoding="utf-8")
                hit = max(hit, sum(sigma.run_rule(txt, att)))
                fp += sum(sigma.run_rule(txt, normal))
            except sigma.SigmaError as e:
                r.check(False, f"{p.name} runs", str(e))
        r.check(hit == len(att), f"Week {w}: rule catches the attack ({hit}/{len(att)})", "test against detection-data/attack.jsonl")
        r.check(fp <= 3, f"Week {w}: false positives on normal data: {fp} (need 3 or fewer)", "test against detection-data/normal.jsonl")
    return r


def res_proof():
    import csv as _csv
    r = Report("SOC residency record")
    for w in range(1, 5):
        sub = _res_week(w)
        r.check(sub.passed, f"Week {w} complete", f"run lil-check soc-res-w{w} and fix what it reports")
    hrs = _csv_dicts(r, ("RES", "record", "hours.csv"), "write SOC/RES/record/hours.csv (date,start_utc,end_utc,hours,activity)")
    total = 0.0
    for x in hrs:
        try:
            total += float(x.get("hours", 0))
        except ValueError:
            pass
    r.check(total >= 120, f"Logged hours: {total:.0f} (need 120)", "the residency is four weeks of about 30 hours")
    t = _need_text(r, ("RES", "record", "residency-record.md"), "write SOC/RES/record/residency-record.md")
    _headings(r, t, ["Overview", "Hours", "Work completed", "Incidents", "Detections", "Supervisor feedback", "Reflection", "Evidence index"], "Record")
    r.check(re.search(r"(?i)simulated", t), "Record states it is the simulated KFL SOC residency", "be accurate about where the residency took place")
    r.info("The residency supervisor (tutor) confirms hours and adds feedback before the record is issued.")
    return r


CHECKS.update({f"soc-res-w{w}": (lambda w=w: _res_week(w)) for w in range(1, 5)})
CHECKS["soc-res-proof"] = res_proof
