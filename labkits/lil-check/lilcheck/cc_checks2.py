"""Computing Core checks added after the content audit: W02 M1/M3, W04 M2/M4, W05 M1/M2, Module 1 proof,
W06 M2/M3, W07 M2, W08 M3, W09 M2/M3, W10 M1/M2 and the capstone pre-check."""
import ast
import csv
import importlib.util
import io
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import cc_data
from .cc_lab import week
from .paths import data_bytes, lil_home
from .report import Report
from .secrets import PATTERNS

UTC = timezone.utc


def _t(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def _need_file(r, p, hint):
    return r.check(p.is_file(), f"{p.name} exists", hint)


def _sections(text, prefix=r"case"):
    """Split markdown into {n: text} by '## Case N' headings."""
    parts = re.split(rf"(?im)^#+\s*{prefix}\s*(\d+)\b.*$", text)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def _git(repo, *args):
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)
    return p.stdout if p.returncode == 0 else ""


def _repo():
    cwd = Path.cwd()
    if (cwd / ".git").exists():
        return cwd
    return week(5) / "kfl-tools"


def _history_secrets(repo):
    """Return a list of (commit, kind) for added lines that look like secrets in the whole history."""
    out, commit = [], None
    for line in _git(repo, "log", "-p", "--all", "--format=commit %H", "--no-color").splitlines():
        if line.startswith("commit "):
            commit = line[7:15]
            continue
        if not line.startswith("+") or line.startswith("+++"):
            continue
        for kind, rx in PATTERNS:
            if kind in ("long secret-looking string", "BitLocker-style recovery key"):
                continue
            if rx.search(line) and not re.search(r"(?i)[:=]\s*(\"\"|''|none|n/a|CHANGE_ME|os\.environ|\$\{|\$[A-Z_])", line):
                out.append((commit, kind))
                break
    return out


def _md_rows(text):
    return [l for l in text.splitlines() if l.strip().startswith("|") and not re.match(r"\s*\|\s*:?-{2,}", l)]


# ---------------- W02 ----------------
def w02_m1():
    r = Report("Computing Core W2 M1: Windows and Linux")
    lab = week(2) / "linux-lab.md"
    if _need_file(r, lab, "write CC/W02/linux-lab.md"):
        t = _t(lab)
        r.check(re.search(r"(?i)\bWSL|VirtualBox|browser", t), "Linux option named", "say which option you used and why")
        r.check(re.search(r"PRETTY_NAME=|VERSION_ID=", t) and re.search(r"\b\d+\.\d+\.\d+[-\w.]*", t), "Real output of os-release and uname -r", "paste the commands' output")
        r.check(re.search(r"(?m)^/home/\S+|^/root\b", t) and re.search(r"\bbin\b.*\betc\b|\betc\b.*\bbin\b", t, re.S), "Output of pwd and ls / present", "paste pwd and ls / output")
    cs = week(2) / "cheatsheet.md"
    if _need_file(r, cs, "write CC/W02/cheatsheet.md"):
        rows = [l for l in _md_rows(_t(cs)) if len([c for c in l.strip().strip("|").split("|") if c.strip()]) >= 3]
        r.check(len(rows) - 1 >= 20, f"Cheat sheet has {max(len(rows) - 1, 0)} rows (need 20)", "task, Windows command, Linux command")
    return r


def w02_m3():
    r = Report("Computing Core W2 M3: Software the admin way")
    log = _t(week(2) / "software-log.md")
    r.check(log, "software-log.md exists", "write CC/W02/software-log.md")
    r.check(re.search(r"apt(-get)? update", log) and re.search(r"apt(-get)? (list --upgradable|upgrade)", log), "Update and upgrade commands recorded", "apt update, apt list --upgradable, apt upgrade")
    for pkg in ("htop", "curl", "tree", "git"):
        r.check(re.search(rf"(?i)\b{pkg}\b[^\n]*\d+\.\d+", log), f"{pkg} installed with its version", f"record '{pkg} --version' or apt policy output")
    r.check(re.search(r"(?m)^curl:\s*/usr/bin/curl", log) and re.search(r"(?m)^coreutils:\s*/(usr/)?bin/ls", log), "dpkg -S owners: curl and coreutils", "paste dpkg -S output")
    ps = _t(week(2) / "setup.ps1")
    ids = re.findall(r"(?im)^\s*winget install\b[^\n]*--id[ =]\S+[^\n]*(?:\s-e\b|--exact)", ps)
    r.check(len(ids) >= 5, f"setup.ps1 installs five apps by exact ID ({len(ids)})", "winget install --id Publisher.App -e")
    r.check(re.search(r"(?i)winget upgrade\b[^\n]*--all", ps), "setup.ps1 updates all apps", "winget upgrade --all")
    plan = _t(week(2) / "update-plan.md")
    for pat, desc in ((r"test", "test first"), (r"schedul|window|night|weekend", "schedule"), (r"backup|snapshot", "backup or snapshot"),
                      (r"record|log|ticket", "record the change"), (r"roll ?back|revert|restore", "rollback")):
        r.check(re.search(pat, plan, re.I), f"Update plan: {desc}", "write CC/W02/update-plan.md with five steps")
    return r


# ---------------- W04 ----------------
def w04_m2():
    r = Report("Computing Core W4 M2: DNS")
    t = _t(week(4) / "dns-lookups.md")
    r.check(re.search(r"\b(dig|nslookup|Resolve-DnsName)\b", t), "Lookup commands recorded", "write CC/W04/dns-lookups.md with commands and answers")
    for rr in ("A", "AAAA", "MX", "TXT", "NS"):
        r.check(re.search(rf"(?<![\w-]){rr}(?![\w-])", t), f"{rr} record looked up", f"look up {rr}")
    r.check("1.1.1.1" in t, "Compared with 1.1.1.1", "query the same name at 1.1.1.1")
    a = _sections(_t(week(4) / "dns-answers.md"))
    for n, pat, desc in ((1, r"stale|old|manual|static|router", "case 1: stale manual entry on the router"),
                         (2, r"\bMX\b", "case 2: missing MX record"), (3, r"expir|registr|renew", "case 3: expired domain registration")):
        r.check(re.search(pat, a.get(n, ""), re.I), desc.capitalize(), "write '## Case N' sections in CC/W04/dns-answers.md")
    return r


def w04_m4():
    r = Report("Computing Core W4 M4: Troubleshooting")
    own = _t(week(4) / "troubleshoot-own.md")
    steps = [r"ipconfig|ip (a|addr)", r"ping\b[^\n]*(gateway|192\.168|10\.)", r"ping\b[^\n]*(1\.1\.1\.1|8\.8\.8\.8)", r"nslookup|dig|Resolve-DnsName",
             r"tracert|traceroute|mtr", r"curl|Test-NetConnection|Invoke-WebRequest", r"(?i)result|conclusion|working|fault"]
    got = sum(bool(re.search(p, own, re.I)) for p in steps)
    r.check(got >= 6, f"Own connection: {got}/7 steps with output", "save each command and its output in CC/W04/troubleshoot-own.md")
    a = _sections(_t(week(4) / "net-cases-answers.md"))
    keys = {1: r"DHCP|169\.254", 2: r"ISP|provider|upstream|modem", 3: r"DNS|resolver", 4: r"firewall|port|443", 5: r"VLAN|guest|switch port"}
    right = sum(bool(re.search(p, a.get(n, ""), re.I)) for n, p in keys.items())
    r.check(right >= 4, f"Remote cases diagnosed: {right}/5 (need 4)", "write '## Case N' sections in CC/W04/net-cases-answers.md: commands, evidence, layer, fix")
    note = _t(week(4) / "incident-note-case3.md")
    for h in ("report", "timeline", "test", "cause", "fix", "prevent"):
        r.check(re.search(rf"(?im)^#+.*{h}", note), f"Incident note: {h} section", "use CC/W04/incident-note-template.md")
    return r


# ---------------- W05 and Module 1 ----------------
def w05_m1():
    r = Report("Computing Core W5 M1: Version control")
    repo = week(5) / "kfl-tools"
    if not r.check((repo / ".git").exists(), "kfl-tools is a Git repository", "git init CC/W05/kfl-tools"):
        return r
    log = _git(repo, "log", "--format=%s").splitlines()
    r.check(len(log) >= 4, f"At least four commits ({len(log)})", "commit each change separately")
    r.check(any(s.startswith("Revert ") for s in log), "A commit was undone with git revert", "git revert <commit>")
    gi = _t(repo / ".gitignore")
    for pat in ("reports/", "*.log", ".env"):
        r.check(pat in gi, f".gitignore covers {pat}", f"add {pat} to .gitignore")
    hits = _history_secrets(repo)
    r.check(not hits, "No secrets anywhere in history" if not hits else f"Possible secrets in commits: {', '.join(c for c, _ in hits[:5])}",
            "revoke the secret, then remove it from history")
    bad = [s for s in log if not s.startswith(("Revert", "Merge")) and (len(s) > 72 or s.split()[0].lower().endswith("ed"))]
    r.check(len(bad) <= 1, "Commit messages are short imperative summaries", "use 'Add ...', 'Fix ...', not 'Added ...'")
    return r


def _merged_branches(repo):
    msgs = _git(repo, "log", "--merges", "--format=%s").splitlines()
    names = set()
    for m in msgs:
        mm = re.search(r"Merge pull request #\d+ from [^/\s]+/(\S+)", m) or re.search(r"Merge branch '([^']+)'", m)
        if mm:
            names.add(mm.group(1))
    return msgs, names


def _conflict_markers(repo):
    out = _git(repo, "grep", "-n", "-E", r"^(<<<<<<< |>>>>>>> )")
    return [l for l in out.splitlines() if l]


def w05_m2():
    r = Report("Computing Core W5 M2: Branches and pull requests")
    repo = _repo()
    if not r.check((repo / ".git").exists(), f"Repository found ({repo.name})", "run this in your kfl-tools repository"):
        return r
    msgs, names = _merged_branches(repo)
    r.check({"add-top-ip", "add-makeni"} <= names | {m.split("/")[-1] for m in names}, "Both feature branches merged (add-top-ip, add-makeni)",
            "merge each through a pull request")
    r.check(any(re.search(r"Merge (branch|remote-tracking branch) '(origin/)?main' into add-top-ip", m) for m in msgs)
            or len(msgs) >= 3, "main was merged into add-top-ip (conflict resolved)", "update add-top-ip from main and resolve the conflict")
    m = _conflict_markers(repo)
    r.check(not m, "No conflict markers left", f"remove markers in: {', '.join(x.split(':')[0] for x in m[:3])}")
    return r


README_SECTIONS = [("what it is", r"what (it|this) (is|does)|overview|about"), ("requirements", r"requirement"), ("install", r"install|set ?up"),
                   ("usage", r"usage|how to use|examples?"), ("configuration", r"config"), ("safety", r"safety|what it changes"),
                   ("troubleshooting", r"troubleshoot"), ("contributing", r"contribut|changes"), ("licence and owner", r"licen[cs]e|owner|contact")]


def module1():
    r = Report("Computing Core Module 1 proof: kfl-tools")
    repo = _repo()
    if not r.check((repo / ".git").exists(), f"Repository found ({repo})", "run this inside kfl-tools or keep it at CC/W05/kfl-tools"):
        return r
    heads = "\n".join(re.findall(r"(?m)^#{1,3}\s+(.+)$", _t(repo / "README.md")))
    for name, pat in README_SECTIONS:
        r.check(re.search(pat, heads, re.I), f"README section: {name}", "use the nine README sections")
    r.check((repo / "LICENSE").is_file() or (repo / "LICENSE.md").is_file(), "LICENSE present", "add an MIT LICENSE")
    r.check((repo / "CHANGELOG.md").is_file(), "CHANGELOG.md present", "list your versions")
    r.check((repo / "docs" / "how-i-tested.md").is_file(), "docs/how-i-tested.md present", "say how and where you tested each tool")
    scripts = [p for p in repo.rglob("*") if p.suffix in (".sh", ".ps1", ".py") and ".git" not in p.parts and not p.name.startswith("test_")]
    helped = [p for p in scripts if re.search(r"--help|-h\b|Usage:|\.SYNOPSIS|argparse", _t(p))]
    r.check(len(helped) >= 4, f"Four or more tools with --help or usage header ({len(helped)} of {len(scripts)})", "add --help or a header comment to every script")
    if shutil.which("shellcheck"):
        sh = [str(p) for p in scripts if p.suffix == ".sh"]
        bad = subprocess.run(["shellcheck", *sh], capture_output=True, text=True).returncode if sh else 0
        r.check(bad == 0, "shellcheck clean", "run shellcheck on each .sh and fix warnings")
    else:
        r.info("shellcheck not installed: sudo apt install shellcheck")
    msgs, _ = _merged_branches(repo)
    r.check(len(msgs) >= 2, f"Two or more merged branches ({len(msgs)})", "make changes on branches and merge through pull requests")
    hits = _history_secrets(repo)
    r.check(not hits, "No secrets in history", "revoke and remove them")
    r.check(not _conflict_markers(repo), "No conflict markers", "remove leftover markers")
    r.info("Then submit the repository link for tutor review against the Module 1 rubric.")
    return r


# ---------------- W06 ----------------
BASE_FEE = {"Bo": 450, "Kenema": 600, "Makeni": 380, "Port Loko": 300}


def ref_fee(route, kg, urgent):
    if route not in BASE_FEE or kg <= 0 or kg > 1000:
        raise ValueError("refused")
    fee = BASE_FEE[route] + max(0.0, kg - 20) * 15
    if urgent:
        fee *= 1.25
    return int(math.floor(fee + 0.5))


def _load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.pop(0)
    return mod


def _day_sheet():
    ns = {}
    exec(data_bytes("cc-w06-day-sheet.py").decode(), ns)
    return ns["DELIVERIES"]


def w06_m2():
    r = Report("Computing Core W6 M2: Loops and functions")
    base = week(6)
    f = base / "day_fees.py"
    if not _need_file(r, f, "write CC/W06/day_fees.py"):
        return r
    try:
        mod = _load_module(f, "day_fees_learner")
    except Exception as e:  # noqa: BLE001
        r.check(False, "day_fees.py imports without errors", f"{type(e).__name__}: {e}")
        return r
    ds = _day_sheet()
    want_tot = {}
    for d in ds:
        want_tot[d["route"]] = want_tot.get(d["route"], 0) + ref_fee(d["route"], d["weight_kg"], d["urgent"])
    try:
        got = {k: round(v) for k, v in mod.route_totals(ds).items()}
        r.check(got == want_tot, "route_totals correct for the 25 deliveries", f"expected {want_tot}")
        r.check(mod.route_totals([]) in ({}, {k: 0 for k in BASE_FEE}), "route_totals([]) handles an empty list", "return an empty result, do not crash")
    except Exception as e:  # noqa: BLE001
        r.check(False, "route_totals runs", f"{type(e).__name__}: {e}")
    try:
        hv = [x["id"] if isinstance(x, dict) else x for x in mod.heavy_deliveries(ds)]
        want_hv = [d["id"] for d in ds if d["weight_kg"] > 500]
        r.check(sorted(hv) == sorted(want_hv), f"heavy_deliveries: {len(want_hv)} over 500 kg", "strictly greater than 500 kg")
        r.check(mod.heavy_deliveries([{"id": "X", "route": "Bo", "weight_kg": 500, "urgent": False}]) in ([],), "Exactly 500 kg is not heavy", "use > 500, not >= 500")
    except Exception as e:  # noqa: BLE001
        r.check(False, "heavy_deliveries runs", f"{type(e).__name__}: {e}")
    try:
        lines = mod.summary_lines(ds)
        grand = sum(want_tot.values())
        r.check(isinstance(lines, list) and any(str(grand) in str(l) or f"{grand:,}" in str(l) for l in lines), f"summary_lines includes the grand total ({grand})", "add a grand total line")
    except Exception as e:  # noqa: BLE001
        r.check(False, "summary_lines runs", f"{type(e).__name__}: {e}")
    try:
        mod.route_totals([{"id": "Z", "route": "Atlantis", "weight_kg": 10, "urgent": False}])
        r.check(False, "Unknown route raises an error", "raise ValueError for unknown routes")
    except Exception:  # noqa: BLE001
        r.check(True, "Unknown route raises an error")
    tf = base / "test_day_fees.py"
    if _need_file(r, tf, "write CC/W06/test_day_fees.py"):
        tree = ast.parse(_t(tf))
        asserts = sum(isinstance(n, ast.Assert) for n in ast.walk(tree)) + len(re.findall(r"pytest\.raises|assertRaises|assert\w+\(", _t(tf)))
        r.check(asserts >= 6, f"Six or more asserts ({asserts})", "add edge cases")
        r.check(re.search(r"\[\]", _t(tf)) and re.search(r"raises|except", _t(tf)), "Tests cover an empty list and an unknown-route error", "add both edge cases")
    return r


def _logs():
    return cc_data.courier_logs()


def _ref_report(day):
    lines = [l for t in _logs().values() for l in t.splitlines() if l.startswith(day)]
    errors = sum(" ERROR " in l for l in lines)
    ips = {}
    for l in lines:
        if "login failed" in l:
            m = re.search(r"ip=(\S+)", l)
            if m:
                ips[m.group(1)] = ips.get(m.group(1), 0) + 1
    top = max(ips.items(), key=lambda kv: (kv[1], kv[0]))[0] if ips else None
    return errors, top


def w06_m3():
    r = Report("Computing Core W6 M3: Reading and writing files")
    script = week(6) / "report.py"
    if not _need_file(r, script, "write CC/W06/report.py"):
        return r
    home = Path(tempfile.mkdtemp())
    try:
        env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONIOENCODING": "utf-8"}
        run = lambda *a: subprocess.run([sys.executable, str(script), *a], capture_output=True, text=True, timeout=60, env=env, cwd=home)
        miss = run("2027-02-14")
        r.check(miss.returncode == 1 and "Traceback" not in miss.stderr, f"Missing log folder: exit 1 with a message ({miss.returncode})", "check the folder exists before reading")
        logs = home / "LIL" / "CC" / "W03" / "courier-logs"
        logs.mkdir(parents=True)
        for name, text in _logs().items():
            (logs / name).write_text(text, encoding="utf-8")
        (logs / "broken.log").write_bytes(b"\xff\xfe not utf-8 \x00\n2027-02-14T00:00:00Z ???\n")
        h = run("--help")
        r.check(h.returncode == 0 and "usage" in h.stdout.lower(), "--help works", "use argparse")
        bad = run("14-02-2027")
        r.check(bad.returncode == 2 and "Traceback" not in bad.stderr, f"Bad date gives exit code 2 ({bad.returncode})", "validate with datetime.strptime and exit 2")
        empty = run("2027-03-15")
        r.check(empty.returncode == 0, f"Date with no logs gives exit code 0 ({empty.returncode})", "an empty day is not an error")
        busy = run("2027-02-14")
        reps = list(home.rglob("report-2027-02-14.txt"))
        if r.check(busy.returncode == 0 and reps, "Report written for 2027-02-14", "write reports/report-DATE.txt as in Week 3"):
            text = reps[0].read_text(encoding="utf-8", errors="replace")
            errors, top = _ref_report("2027-02-14")
            r.check(re.search(rf"\b{errors}\b", text), f"ERROR count correct ({errors})", "count ' ERROR ' lines for the date")
            r.check(top and top in text, "Top failed-login IP correct", "count ip= on 'login failed' lines")
        r.check(_need_file(r, week(6) / "test_report.py", "write CC/W06/test_report.py"), "Tests written", "test count_errors and top_ip")
    finally:
        shutil.rmtree(home, ignore_errors=True)
    return r


# ---------------- W07 ----------------
NOW_W07 = datetime(2027, 4, 7, 8, 0, tzinfo=UTC)


def _ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def ref_tracking(now=NOW_W07):
    rows, errors = {}, []
    for name, text in sorted(cc_data.api_samples().items()):
        try:
            sh = json.loads(text)["shipment"]
            last = max(sh["events"], key=lambda e: e["time"])
        except (KeyError, ValueError, TypeError):
            errors.append(name)
            continue
        hrs = round((now - _ts(last["time"])).total_seconds() / 3600, 1)
        rows[sh["id"]] = {"status": last["status"], "last_city": last["location"]["city"], "last_scan_utc": last["time"], "hours_since_scan": hrs}
    return rows, errors


def w07_m2():
    r = Report("Computing Core W7 M2: JSON and APIs")
    base = week(7)
    script = base / "tracking.py"
    if not _need_file(r, script, "write CC/W07/tracking.py"):
        return r
    tmp = Path(tempfile.mkdtemp())
    try:
        shutil.copytree(base / "api-samples", tmp / "api-samples") if (base / "api-samples").is_dir() else None
        env = {k: v for k, v in os.environ.items() if k != "COURIER_TOKEN"}
        p = subprocess.run([sys.executable, str(script), "--now", "2027-04-07T08:00:00Z"], capture_output=True, text=True, timeout=60, cwd=tmp, env=env)
        out = tmp / "tracking.csv"
        if r.check(p.returncode in (0, 1) and out.is_file(), "tracking.csv written", (p.stderr or "run it in CC/W07 with --now")[-200:]):
            ref, errs = ref_tracking()
            got = {row.get("shipment_id"): row for row in csv.DictReader(io.StringIO(out.read_text(encoding="utf-8-sig")))}
            ok = 0
            for sid, want in ref.items():
                g = got.get(sid)
                try:
                    if g and g["status"] == want["status"] and g["last_city"] == want["last_city"] and g["last_scan_utc"].rstrip("Z") == want["last_scan_utc"].rstrip("Z") \
                            and abs(float(g["hours_since_scan"]) - want["hours_since_scan"]) <= 0.1:
                        ok += 1
                except (KeyError, ValueError):
                    pass
            r.check(ok == len(ref) and len(got) == len(ref), f"tracking.csv rows correct: {ok}/{len(ref)}", "last event by time; hours to one decimal from --now")
            r.check(all(e.split(".")[0] in (p.stdout + p.stderr) for e in errs), "The 2 error files are reported", "print which files could not be used and why")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    src = _t(script)
    r.check(re.search(r"COURIER_TOKEN", src) and re.search(r"os\.environ|getenv", src), "Live mode reads COURIER_TOKEN from the environment", "never put the token in code")
    r.check(re.search(r"timeout\s*=\s*10\b", src), "10-second timeout", "pass timeout=10")
    r.check("401" in src and "429" in src, "401 and 429 handled", "give a clear message for each")
    r.check(not re.search(r"(?i)token\s*=\s*['\"][A-Za-z0-9_\-]{8,}", src), "No token value in the code", "read it from COURIER_TOKEN only")
    return r


# ---------------- W08 ----------------
def _months(d1, d2):
    return (d2.year - d1.year) * 12 + d2.month - d1.month + 1


def ref_small(db, d_from, d_to):
    con = sqlite3.connect(db)
    rows = con.execute("SELECT customer_id, COUNT(*), SUM(fee) FROM shipments WHERE shipped_on BETWEEN ? AND ? GROUP BY customer_id", (d_from, d_to)).fetchall()
    con.close()
    # Agreed KFL definition: the quarter of active customers (rounded down) with the lowest revenue in the range; ties by customer_id.
    small = sorted(rows, key=lambda x: (x[2], x[0]))[: len(rows) // 4]
    total = sum(x[2] for x in rows)
    return len(small), round(100 * sum(x[2] for x in small) / total, 1) if total else 0.0


def w08_m3():
    r = Report("Computing Core W8 M3: Business questions")
    script = week(8) / "small_customers.py"
    if not _need_file(r, script, "write CC/W08/small_customers.py"):
        return r
    tmp = Path(tempfile.mkdtemp())
    try:
        db = tmp / "kfl.db"
        cc_data.reference_db(db)
        for a, b in (("2027-02-01", "2027-04-30"), ("2027-03-01", "2027-03-31")):
            p = subprocess.run([sys.executable, str(script), "--db", str(db), "--from", a, "--to", b], capture_output=True, text=True, timeout=60)
            n, share = ref_small(db, a, b)
            out = p.stdout
            mn = re.search(r"(?im)^small customers:\s*(\d+)", out)
            ms = re.search(r"(?im)^revenue share:\s*([\d.]+)\s*%", out)
            r.check(p.returncode == 0 and mn and int(mn.group(1)) == n, f"{a} to {b}: small customers = {n}", "print 'small customers: N' using the agreed definition")
            r.check(ms and abs(float(ms.group(1)) - share) <= 0.1, f"{a} to {b}: revenue share = {share}%", "print 'revenue share: X%' to one decimal")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    src = _t(script)
    r.check(not re.search(r"(?is)execute\(\s*f[\"']|execute\([^)]*%\s*\(|execute\([^)]*\.format\(", src), "SQL uses parameters, not string formatting", "use ? placeholders")
    brief = _t(week(8) / "small-customers-brief.md")
    r.check(re.search(r"(?i)definition", brief) and brief.count("|") >= 6 and re.search(r"(?i)caveat|limitation", brief) and re.search(r"(?i)recommend", brief),
            "Brief: definition, table, caveats, recommendation", "write CC/W08/small-customers-brief.md")
    return r


# ---------------- W09 ----------------
def w09_m2():
    r = Report("Computing Core W9 M2: Accounts and least privilege")
    from .paths import load
    spec = {a["user"]: a for a in load("cc-w09-messy-accounts-spec.json")["accounts"]}
    rev = list(csv.DictReader(io.StringIO(_t(week(9) / "account-review.csv"))))
    r.check(len(rev) >= len(spec) and all((x.get("reason") or "").strip() for x in rev), f"Review covers all {len(spec)} accounts with reasons", "write CC/W09/account-review.csv")
    roles = _t(week(9) / "roles.md")
    r.check(len(_md_rows(roles)) >= 6 and re.search(r"(?i)separation of duties|segregation", roles), "RBAC matrix with 5+ roles and a separation-of-duties rule", "write CC/W09/roles.md")
    if not sys.platform.startswith("linux") or not Path("/etc/passwd").is_file():
        r.info("Run this check in your Linux lab to verify the accounts' final state.")
        return r
    import grp
    import pwd
    users = {p.pw_name: p for p in pwd.getall()} if hasattr(pwd, "getall") else {p.pw_name: p for p in pwd.getpwall()}
    sudo = set(grp.getgrnam("sudo").gr_mem) if "sudo" in [g.gr_name for g in grp.getgrall()] else set()
    try:
        approvers = set(grp.getgrnam("approvers").gr_mem)
    except KeyError:
        approvers = set()
    try:
        shadow = {l.split(":")[0]: l.split(":")[1] for l in Path("/etc/shadow").read_text().splitlines()}
    except PermissionError:
        shadow = None
        r.info("Run with sudo to check locked accounts: sudo lil-check cc-w09-m2")
    nologin = lambda u: u in users and users[u].pw_shell.endswith(("nologin", "false"))
    locked = lambda u: u not in users or (shadow is not None and shadow.get(u, "").startswith(("!", "*"))) or nologin(u)
    if not r.check(any(u in users for u in spec), "Practice accounts exist", "run: sudo bash CC/W09/messy-accounts.sh"):
        return r
    for u, a in spec.items():
        k = a["key"]
        if k == "keep":
            r.check(u in users, f"{u} kept", "this account is needed")
        if k.startswith("remove-admin"):
            r.check(u not in sudo, f"{u} removed from sudo", f"sudo gpasswd -d {u} sudo")
        if k in ("nologin", "remove-admin-and-nologin"):
            r.check(nologin(u), f"{u} has a nologin shell", f"sudo usermod -s /usr/sbin/nologin {u}")
        if k == "lock" and shadow is not None:
            r.check(locked(u), f"{u} locked or removed", f"sudo usermod -L {u} (or userdel)")
        if k == "remove-approvers":
            r.check(u not in approvers, f"{u} removed from approvers (separation of duties)", f"sudo gpasswd -d {u} approvers")
    extra = sudo & set(spec) - {"kfl-kwame", "kfl-ama"}
    r.check(not extra, "Only IT accounts in sudo", f"remove: {', '.join(sorted(extra))}")
    return r


def w09_m3():
    r = Report("Computing Core W9 M3: Encryption basics")
    log = _t(week(9) / "crypto-log.md")
    hashes = re.findall(r"\b[0-9a-f]{64}\b", log)
    r.check(len(set(hashes)) >= 4, "Hashes recorded, including a changed hash after a one-character edit", "record before and after hashes")
    r.check(re.search(r"age-keygen|\bage\b.*-r\b|age1[0-9a-z]{20,}", log) and re.search(r"(?i)decrypt", log), "age encryption and decryption recorded", "record the commands and a successful decrypt")
    r.check(re.search(r"Good \"[^\"]+\" signature", log) and re.search(r"(?i)Could not verify|verify failed|signature verification failed", log),
            "SSH signature verified, then failed after a change", "ssh-keygen -Y sign / -Y verify, then edit the file")
    r.check(re.search(r"(?i)salt", log), "Salted hashing demonstrated", "show equal passwords give different salted hashes")
    r.check("AGE-SECRET-KEY-" not in log and "PRIVATE KEY-----" not in log, "No private key pasted into the log", "never record private keys")
    gi = _t(week(9) / ".gitignore") + _t(week(5) / "kfl-tools" / ".gitignore")
    r.check(re.search(r"(?m)^\*?\.?key|^id_|age.*key|\*\.age-key|keys/", gi), ".gitignore covers key files", "add key file patterns to .gitignore")
    repo = week(5) / "kfl-tools"
    if (repo / ".git").exists():
        hist = _git(repo, "log", "-p", "--all", "--format=")
        r.check("AGE-SECRET-KEY-" not in hist and "PRIVATE KEY-----" not in hist, "No private key in any commit", "revoke the key and remove it from history")
    g = _t(week(9) / "hawa-guidance.md")
    r.check(len([l for l in g.splitlines() if l.strip()]) >= 5 and re.search(r"(?i)public key", g) and re.search(r"(?i)hash|sign", g) and re.search(r"(?i)channel|phone|separately", g),
            "Five lines of guidance for Hawa", "encrypt to the accountant's public key, share the hash separately, never plain email")
    return r


# ---------------- W10 ----------------
LAW_KEY = {1: "33", 2: "35", 3: None, 4: "36", 5: "38", 6: "37"}


def w10_m1():
    r = Report("Computing Core W10 M1: Ethics and law")
    a = _sections(_t(week(10) / "law-answers.md"))
    right = 0
    for n, sec in LAW_KEY.items():
        t = a.get(n, "")
        if sec is None:
            right += bool(re.search(r"(?i)\bnone\b|no offen|authori[sz]ed", t)) and not re.search(r"\b3[3-8]\b", t)
        else:
            right += bool(re.search(rf"(?:s\.|section)\s*{sec}\b", t, re.I))
    r.check(right >= 5, f"Law cases mapped: {right}/6 (need 5)", "write '## Case N' sections in CC/W10/law-answers.md naming the section (s.33 to s.38) or 'none'")
    c = _t(week(10) / "code-of-conduct.md")
    rules = [l for l in c.splitlines() if re.match(r"\s*(\d+[.)]|[-*])\s+\S", l)]
    r.check(len(rules) >= 10, f"Ten rules ({len(rules)})", "write ten numbered rules")
    for pat, desc in ((r"need to know|need-to-know|only what", "need-to-know access"), (r"permission|authori", "no testing without permission"),
                      (r"cop(y|ying)|personal device|take data", "no copying data"), (r"mistake|report", "reporting mistakes"), (r"password|credential|MFA", "protecting credentials")):
        r.check(re.search(pat, c, re.I), f"Code covers {desc}", f"add a rule on {desc}")
    return r


def w10_m2():
    r = Report("Computing Core W10 M2: Tickets, change and on-call")
    t = _sections(_t(week(10) / "tickets-rewritten.md"), "ticket")
    good = [n for n, x in t.items() if re.search(r"(?i)priority\s*[:\-]?\s*P?[1-4]", x) and re.search(r"(?i)impact", x)
            and re.search(r"(?i)tried|steps", x) and re.search(r"\d{1,2}:\d{2}|\d{4}-\d{2}-\d{2}", x)]
    r.check(len(good) >= 5, f"Five tickets rewritten with time, steps tried, impact and priority ({len(good)})", "use '## Ticket N' sections in CC/W10/tickets-rewritten.md")
    c = _t(week(10) / "change-record.md")
    for h in ("risk", "test", "schedul", "communicat", "rollback|back-out|backout", "approv"):
        r.check(re.search(rf"(?im)^#+.*({h})", c), f"Change record: {h.split('|')[0]} section", "use CC/W10/change-record-template.md")
    i = _t(week(10) / "incident-response.md")
    r.check(len(re.findall(r"(?im)^#+.*status update", i)) >= 2 or len(re.findall(r"(?i)status update", i)) >= 3, "Status updates at each stage", "write an update at each timed message")
    r.check(re.search(r"(?i)escalat", i), "Escalation decision recorded", "say when and to whom you escalated")
    r.check(re.search(r"(?im)^#+.*(post-incident|review)", i) and re.search(r"(?i)action|owner", i) and not re.search(r"(?i)\bblame (him|her|them)\b|fault of", i),
            "Blameless post-incident review with owned actions", "add a review section with actions and owners")
    return r


# ---------------- Capstone pre-check ----------------
CAP_DATES = ("2027-02-15", "2027-04-07")


def ref_capstone(day, db):
    d = date.fromisoformat(day)
    yday = (d - timedelta(days=1)).isoformat()
    con = sqlite3.connect(db)
    by = {}
    for route, status, n in con.execute("SELECT r.name, s.status, COUNT(*) FROM shipments s JOIN routes r USING(route_id) WHERE s.shipped_on = ? GROUP BY 1, 2", (yday,)):
        by.setdefault(route, {})[status] = n
    rev = con.execute("SELECT COALESCE(SUM(fee), 0) FROM shipments WHERE shipped_on = ?", (yday,)).fetchone()[0]
    unpaid = con.execute("""SELECT COALESCE(SUM(s.fee - COALESCE(p.paid, 0)), 0) FROM shipments s
        LEFT JOIN (SELECT shipment_id, SUM(amount) paid FROM payments WHERE paid_on < ? GROUP BY shipment_id) p USING(shipment_id)
        WHERE s.shipped_on < ? AND s.fee > COALESCE(p.paid, 0)""", (day, (d - timedelta(days=30)).isoformat())).fetchone()[0]
    con.close()
    ops = {"shipments_by_route_status": by, "revenue": rev, "unpaid_over_30_days": unpaid} if by or rev else "unavailable"
    lines = [l for t in cc_data.courier_logs().values() for l in t.splitlines() if l.startswith(yday)]
    if lines:
        comp = {}
        for l in lines:
            p = l.split()
            if len(p) > 2 and p[1] == "ERROR":
                comp[p[2]] = comp.get(p[2], 0) + 1
        ips = {}
        for l in lines:
            m = re.search(r"login failed.*ip=(\S+)", l)
            if m:
                ips[m.group(1)] = ips.get(m.group(1), 0) + 1
        integ = {"errors_by_component": comp, "failed_logins": sum(ips.values()),
                 "top_failed_ip": max(ips.items(), key=lambda kv: (kv[1], kv[0]))[0] if ips else None, "anomaly": any(v > 100 for v in ips.values())}
    else:
        integ = "unavailable"
    now = datetime.combine(d, datetime.min.time(), UTC) + timedelta(hours=8)
    rows, _ = ref_tracking(now)
    stale = sorted(k for k, v in rows.items() if v["status"] != "delivered" and v["hours_since_scan"] > 48)
    in_range = any(abs((now - _ts(v["last_scan_utc"])).days) <= 7 for v in rows.values())
    track = {"stale_shipments": stale} if in_range else "unavailable"
    return {"operations": ops, "integration": integ, "tracking": track}


CAP_CONFIG = """[data]
db = "{db}"
logs_dir = "{logs}"
samples_dir = "{samples}"

[health]
hosts = []

[output]
dir = "{out}"
"""


def capstone():
    r = Report("Computing Core capstone pre-check: kfl-daily")
    repo = _repo()
    if not r.check((repo / ".git").exists(), f"Repository found ({repo})", "run this inside kfl-tools or keep it at CC/W05/kfl-tools"):
        return r
    entry = next((c for c in ([sys.executable, str(repo / "kfl_daily.py")] if (repo / "kfl_daily.py").is_file() else None,
                              [sys.executable, "-m", "kfl_daily"] if (repo / "kfl_daily").is_dir() else None) if c), None)
    if not r.check(entry, "kfl_daily.py or package kfl_daily found", "see the capstone brief: run as python kfl_daily.py or python -m kfl_daily"):
        return r
    tmp = Path(tempfile.mkdtemp())
    try:
        cap = week(10) / "capstone"
        db = tmp / "kfl.db"
        cc_data.reference_db(db)
        logs, samples, out = tmp / "logs", tmp / "samples", tmp / "out"
        logs.mkdir(); samples.mkdir(); out.mkdir()
        for n, t in cc_data.courier_logs().items():
            (logs / n).write_text(t, encoding="utf-8")
        for n, t in cc_data.api_samples().items():
            (samples / n).write_text(t, encoding="utf-8")
        cfg = tmp / "config.toml"
        cfg.write_text(CAP_CONFIG.format(db=db.as_posix(), logs=logs.as_posix(), samples=samples.as_posix(), out=out.as_posix()), encoding="utf-8")
        env = {k: v for k, v in os.environ.items()}
        run = lambda *a: subprocess.run(entry + list(a), capture_output=True, text=True, timeout=180, cwd=repo, env=env)
        h = run("--help")
        r.check(h.returncode == 0 and "--date" in h.stdout, "--help shows --date", "use argparse")
        bad = run("--date", "15/02/2027", "--config", str(cfg), "--out", str(out))
        r.check(bad.returncode == 2 and "Traceback" not in bad.stderr, f"Bad date: exit 2 ({bad.returncode})", "validate input and exit 2")
        for day in CAP_DATES:
            p = run("--date", day, "--config", str(cfg), "--out", str(out))
            ref = ref_capstone(day, db)
            partial = any(v == "unavailable" for v in ref.values())
            r.check(p.returncode == (1 if partial else 0) and "Traceback" not in p.stderr, f"{day}: exit code {p.returncode} (expected {1 if partial else 0})",
                    "0 ok, 1 when a section is unavailable")
            md, js = out / f"daily-{day}.md", out / f"daily-{day}.json"
            r.check(md.is_file() and (out / f"daily-{day}.html").is_file(), f"{day}: Markdown and HTML reports written", "write reports/daily-DATE.md and .html")
            if not r.check(js.is_file(), f"{day}: JSON report written", "write daily-DATE.json with the keys in the brief"):
                continue
            try:
                got = json.loads(js.read_text(encoding="utf-8"))
            except ValueError:
                r.check(False, f"{day}: JSON report is valid", "write valid JSON")
                continue
            for sec in ("operations", "integration", "tracking"):
                r.check(got.get(sec) == ref[sec], f"{day}: {sec} section correct", "compare with the brief's definitions (yesterday = date minus one day, UTC)")
            r.check(all(k in got for k in ("health", "housekeeping")), f"{day}: health and housekeeping sections present", "add them, or 'unavailable'")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    tests = [n for p in repo.rglob("test_*.py") if ".git" not in p.parts for n in re.findall(r"(?m)^\s*def (test_\w+)", _t(p))]
    r.check(len(tests) >= 8, f"Eight or more tests ({len(tests)})", "test at least eight functions")
    wf = list((repo / ".github" / "workflows").glob("*.yml")) if (repo / ".github" / "workflows").is_dir() else []
    r.check(wf, "CI workflow present", "copy the starter ci.yml to .github/workflows/")
    for f in ("README.md", "CHANGELOG.md", "requirements.txt", "docs/report.md"):
        r.check((repo / f).is_file(), f"{f} present", f"add {f}")
    r.check(any(repo.rglob("change-record*.md")), "Change record present", "add your change record")
    r.check(not _history_secrets(repo), "No secrets in the repository history", "revoke and remove them")
    msgs, _ = _merged_branches(repo)
    r.check(len(msgs) >= 5, f"Five or more merged pull requests ({len(msgs)})", "one section per pull request")
    r.info("CI status on GitHub and the defence are reviewed by your tutor.")
    return r


CHECKS = {"cc-w02-m1": w02_m1, "cc-w02-m3": w02_m3, "cc-w04-m2": w04_m2, "cc-w04-m4": w04_m4, "cc-w05-m1": w05_m1, "cc-w05-m2": w05_m2,
          "cc-module1": module1, "cc-w06-m2": w06_m2, "cc-w06-m3": w06_m3, "cc-w07-m2": w07_m2, "cc-w08-m3": w08_m3, "cc-w09-m2": w09_m2,
          "cc-w09-m3": w09_m3, "cc-w10-m1": w10_m1, "cc-w10-m2": w10_m2, "cc-capstone": capstone}
