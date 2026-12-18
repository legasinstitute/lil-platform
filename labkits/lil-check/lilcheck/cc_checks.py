"""Computing Core lab checks. Read-only on learner files; learner code runs in a subprocess with a time limit."""
import csv
import hashlib
import io
import json
import os
import random
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from . import cc_data
from .cc_lab import week
from .checks import _csv_rows, _no_secrets
from .paths import data_bytes
from .report import Report


def _key_csv(name, col):
    return {r["id"]: r[col] for r in csv.DictReader(io.StringIO(data_bytes(name).decode()))}


def _norm(v):
    return re.sub(r"[^a-z0-9.]", "", (v or "").lower())


def _need(r, path, hint):
    return r.check(path.exists(), f"{path.name} exists", hint)


def _run_py(code, timeout=20, cwd=None):
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=timeout, cwd=cwd)
    return p.returncode, p.stdout, p.stderr


# ---------------- week 1 ----------------
def w01_m1():
    r = Report("Computing Core W1 M1: CPU, memory and storage")
    f = week(1) / "my-machine.txt"
    if _need(r, f, "save your sysinfo output as CC/W01/my-machine.txt"):
        t = f.read_text(encoding="utf-8", errors="replace").lower()
        for word, label in (("core", "CPU cores"), ("mem", "memory"), ("disk", "disk")):
            r.check(word in t or (word == "disk" and ("ssd" in t or "hdd" in t or "rota" in t)), f"Output includes {label}", f"run the sysinfo script and keep the {label} lines")
    return r


def w01_m2():
    r = Report("Computing Core W1 M2: Processes")
    f = week(1) / "process-puzzle.csv"
    if not _need(r, f, "run: lil-check seed cc-w01"):
        return r
    key = _key_csv("cc-w01-process-puzzle.csv", "key")
    got = {row["id"]: row for row in _csv_rows(f)}
    right = sum(1 for k, v in key.items() if _norm(got.get(k, {}).get("verdict")) == v)
    r.check(right >= 11, f"Process verdicts correct: {right}/12 (need 11)", "check path, signer, parent and look-alike names")
    noev = [k for k in key if len((got.get(k, {}).get("evidence") or "").split()) < 2]
    r.check(not noev, "Evidence given for every process", "add evidence for rows " + ", ".join(noev[:5]))
    return r


def w01_m3():
    r = Report("Computing Core W1 M3: Baseline")
    f = week(1) / "baseline.md"
    if _need(r, f, "save your baseline as CC/W01/baseline.md"):
        t = f.read_text(encoding="utf-8", errors="replace").lower()
        for w in ("idle", "cpu", "memory", "swap", "disk"):
            r.check(w in t, f"Baseline records {w}", f"add {w}")
    return r


# ---------------- week 2 ----------------
def w02_m2():
    r = Report("Computing Core W2 M2: Users and permissions")
    if not sys.platform.startswith("linux"):
        r.info("Run this check inside your Linux lab (WSL, VirtualBox or the browser Linux).")
        return r
    import grp
    for path, group, others in (("/srv/kfl/payroll", "finance", 0), ("/srv/kfl/schedules", "operations", 5)):
        p = Path(path)
        if not r.check(p.is_dir(), f"{path} exists", "run CC/W02/practice-tree.sh with sudo"):
            continue
        st = p.stat()
        gname = grp.getgrgid(st.st_gid).gr_name
        r.check(gname == group, f"{path} group is {group} ({gname})", f"sudo chown root:{group} {path}")
        r.check((st.st_mode & 0o070) == 0o070, f"{path}: group can read, write and enter", f"sudo chmod g+rwx {path}")
        r.check((st.st_mode & 0o007) == others, f"{path}: others have {'no access' if others == 0 else 'read and enter only'}",
                f"sudo chmod o={'-' if others == 0 else 'rx'} {path}")
    return r


# ---------------- week 3 ----------------
def _logs_by_name():
    return cc_data.courier_logs()


def w03_m1():
    r = Report("Computing Core W3 M1: Organise the courier logs")
    base = week(3) / "courier-logs"
    if not _need(r, base, "run: lil-check seed cc-w03"):
        return r
    top = [p.name for p in base.iterdir() if p.is_file()]
    r.check(not top, f"No loose files left at the top ({len(top)})", "move every file into by-month/ or errors/")
    jan = list((base / "by-month" / "2027-01").glob("courier-2027-01-*.log"))
    feb = list((base / "by-month" / "2027-02").glob("courier-2027-02-*.log"))
    errs = list((base / "errors").glob("courier-errors-*.log"))
    r.check(len(jan) == 31, f"January: {len(jan)}/31 daily logs", "include the renamed January file")
    r.check(len(feb) == 28, f"February: {len(feb)}/28 daily logs", "include the two renamed February files")
    r.check(len(errs) == 2, f"Error logs in errors/: {len(errs)}/2", "move courier-errors-*.log into errors/")
    gen = _logs_by_name()
    wrong = []
    for p in jan + feb:
        first = p.read_text(encoding="utf-8", errors="replace").split("\n", 1)[0]
        if not first.startswith(p.name[8:18]):
            wrong.append(p.name)
    r.check(not wrong, "Every daily log's name matches its first line's date", "check: " + ", ".join(wrong[:3]))
    total = sum(1 for p in base.rglob("*.log") for _ in p.open(encoding="utf-8", errors="replace"))
    expect = sum(t.count("\n") for t in gen.values())
    r.check(total == expect, f"No log lines lost ({total}/{expect})", "you may have deleted or overwritten a file; reset and redo")
    return r


def w03_m2():
    r = Report("Computing Core W3 M2: Pipes, filters and search")
    f = week(3) / "feb14-failed-logins.txt"
    if _need(r, f, "save the 14 February failed-login lines with redirection"):
        expect = sum(1 for t in _logs_by_name().values() for l in t.splitlines() if l.startswith("2027-02-14") and "login failed" in l)
        got = sum(1 for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if "login failed" in l and l.startswith("2027-02-14"))
        r.check(got == expect, f"Failed-login lines saved: {got}/{expect}", "grep for 'login failed' and the date across all logs, including errors/")
    a = week(3) / "answers-m2.md"
    if _need(r, a, "write your pipelines and answers in CC/W03/answers-m2.md"):
        t = a.read_text(encoding="utf-8", errors="replace")
        r.check("203.0.113.45" in t, "Top source IP for 14 February identified", "count IPs on failed-login lines")
        r.check(t.count("|") >= 6, "Pipelines are included", "paste the exact pipeline for each answer")
    return r


def w03_m3():
    r = Report("Computing Core W3 M3: Shell scripts")
    script = week(3) / "report.sh"
    if not _need(r, script, "write CC/W03/report.sh"):
        return r
    if not shutil.which("bash"):
        r.info("bash not found: run this check in your Linux lab.")
        return r
    if shutil.which("shellcheck"):
        sc = subprocess.run(["shellcheck", str(script)], capture_output=True, text=True)
        r.check(sc.returncode == 0, "shellcheck reports no warnings", "run shellcheck report.sh and fix each warning")
    else:
        r.info("shellcheck not installed: sudo apt install shellcheck")
    home = Path(tempfile.mkdtemp())
    try:
        logs = home / "LIL" / "CC" / "W03" / "courier-logs"
        logs.mkdir(parents=True)
        for name, text in _logs_by_name().items():
            (logs / name).write_text(text, encoding="utf-8")
        env = {**os.environ, "HOME": str(home)}
        run = lambda d: subprocess.run(["bash", str(script), d], capture_output=True, text=True, timeout=60, env=env, cwd=home)
        bad = run("14-02-2027")
        r.check(bad.returncode == 2, f"Bad date gives exit code 2 ({bad.returncode})", "validate the date format and exit 2")
        empty = run("2027-03-15")
        r.check(empty.returncode == 0, f"Date with no logs gives exit code 0 ({empty.returncode})", "do not crash when nothing matches (grep returns 1)")
        busy = run("2027-02-14")
        reports = list(home.rglob("report-2027-02-14.txt"))
        ok = busy.returncode == 0 and reports
        if r.check(ok, "Report written for 2027-02-14", "write reports/report-DATE.txt"):
            text = reports[0].read_text(encoding="utf-8", errors="replace")
            errors = sum(1 for t in _logs_by_name().values() for l in t.splitlines() if l.startswith("2027-02-14") and " ERROR " in l)
            r.check(re.search(rf"\b{errors}\b", text), f"ERROR count correct ({errors})", "count ' ERROR ' lines for the date across all logs")
            r.check("203.0.113.45" in text, "Top failed-login IP reported", "add the top source IP for failed logins")
    finally:
        shutil.rmtree(home, ignore_errors=True)
    return r


# ---------------- week 4 ----------------
def w04_m1():
    r = Report("Computing Core W4 M1: Subnets")
    f = week(4) / "subnet-quiz.csv"
    if not _need(r, f, "run: lil-check seed cc-w04"):
        return r
    key = {row["id"]: row for row in csv.DictReader(io.StringIO(data_bytes("cc-w04-subnet-quiz-key.csv").decode()))}
    got = {row["id"]: row for row in _csv_rows(f)}
    cols = ("network", "broadcast", "first_usable", "last_usable", "usable_hosts")
    right = sum(1 for k, row in key.items() if all(_norm(got.get(k, {}).get(c)) == _norm(row[c]) for c in cols))
    r.check(right >= 9, f"Subnet answers fully correct: {right}/10 (need 9)", "first and last addresses are network and broadcast")
    plan = week(4) / "makeni-plan.md"
    if _need(r, plan, "write CC/W04/makeni-plan.md"):
        nets = re.findall(r"10\.20\.\d+\.\d+/\d+", plan.read_text(encoding="utf-8", errors="replace"))
        import ipaddress
        try:
            objs = [ipaddress.ip_network(n, strict=True) for n in dict.fromkeys(nets)]
            inside = all(o.subnet_of(ipaddress.ip_network("10.20.0.0/16")) for o in objs)
            overlap = any(a.overlaps(b) for i, a in enumerate(objs) for b in objs[i + 1:])
            r.check(len(objs) >= 4 and inside and not overlap, f"Four or more valid, non-overlapping subnets inside 10.20.0.0/16 ({len(objs)})",
                    "write each subnet as network/prefix, e.g. 10.20.1.0/24")
        except ValueError as e:
            r.check(False, "Subnets are valid network addresses", f"fix: {e}")
    return r


# ---------------- week 6 ----------------
BASE_FEE = {"Bo": 450, "Kenema": 600, "Makeni": 380, "Port Loko": 300}


def ref_fee(route, w, urgent):
    if route not in BASE_FEE or not (0 < w <= 1000):
        raise ValueError
    f = Decimal(BASE_FEE[route]) + max(Decimal(str(w)) - 20, 0) * 15
    if urgent:
        f *= Decimal("1.25")
    return int(f.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def w06_m1():
    r = Report("Computing Core W6 M1: Fee calculator")
    f = week(6) / "fee.py"
    if not _need(r, f, "run: lil-check seed cc-w06"):
        return r
    rng = random.Random(606)
    cases = [(row["route"], float(row["weight_kg"]), row["urgent"] == "y") for row in csv.DictReader(io.StringIO(data_bytes("cc-w06-fee-cases.csv").decode()))]
    cases += [(rng.choice(list(BASE_FEE)), round(rng.uniform(0.5, 999), 1), rng.random() < 0.3) for _ in range(20)]
    bad = [("Lungi", 10, False), ("Bo", 0, False), ("Bo", -5, False), ("Bo", 1200, False)]
    code = ("import json,sys,importlib.util\n"
            f"s=importlib.util.spec_from_file_location('fee', {str(f)!r}); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
            f"cases={cases!r}; bad={bad!r}; out=[]\n"
            "for c in cases:\n    try: out.append(m.calculate_fee(*c))\n    except Exception as e: out.append('ERR:'+type(e).__name__)\n"
            "errs=[]\nfor c in bad:\n    try: m.calculate_fee(*c); errs.append('none')\n    except Exception as e: errs.append(type(e).__name__)\n"
            "print(json.dumps([out,errs]))")
    try:
        rc, out, err = _run_py(code, cwd=str(f.parent))
        got, errs = json.loads(out.strip().splitlines()[-1])
    except Exception:
        r.check(False, "calculate_fee can be imported and run", "make sure fee.py defines calculate_fee(route, weight_kg, urgent) and imports cleanly")
        return r
    right = sum(1 for c, g in zip(cases, got) if g == ref_fee(*c))
    r.check(right == len(cases), f"Fees correct: {right}/{len(cases)}", "re-read fee-rules.md: extra kg, 25% urgent, round half up")
    r.check(all(e == "ValueError" for e in errs), "Invalid inputs raise ValueError", "unknown route, zero, negative or >1000 kg must raise ValueError")
    return r


# ---------------- week 7 ----------------
ROUTE_MAP = {"bo": "Bo", "kenema": "Kenema", "makeni": "Makeni", "portloko": "Port Loko"}


def ref_clean():
    rows = list(csv.DictReader(io.StringIO(cc_data.shipments_export().lstrip("\ufeff"))))
    seen, clean, rejected, dups = set(), [], [], 0
    for row in rows:
        if row["shipment_id"] in seen:
            dups += 1
            continue
        seen.add(row["shipment_id"])
        route = ROUTE_MAP.get(re.sub(r"[^a-z]", "", row["route"].lower()))
        wtxt = re.sub(r"[^\d.\-]", "", row["weight"].replace(",", ""))
        d = None
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                d = datetime.strptime(row["date"], fmt).date()
                break
            except ValueError:
                pass
        if not route or not wtxt or float(wtxt) <= 0 or d is None:
            rejected.append(row["shipment_id"])
            continue
        clean.append((row["shipment_id"], d, route, float(wtxt)))
    return clean, rejected, dups


def w07_m1():
    r = Report("Computing Core W7 M1: Cleaning the shipments export")
    base = week(7)
    raw = base / "shipments-export.csv"
    if not _need(r, raw, "run: lil-check seed cc-w07"):
        return r
    r.check(hashlib.sha256(raw.read_bytes()).hexdigest() == hashlib.sha256(cc_data.shipments_export().encode("utf-8")).hexdigest(),
            "Raw export unchanged", "never edit the raw file; reseed with lil-check reset or copy it back")
    clean, rejected, dups = ref_clean()
    for name, n in (("clean.csv", len(clean)), ("rejected.csv", len(rejected))):
        f = base / name
        if _need(r, f, f"write {name}"):
            got = len(_csv_rows(f))
            r.check(got == n, f"{name}: {got} rows (expected {n})", "check route variants, weight formats, date formats and duplicates")
    rej = base / "rejected.csv"
    if rej.exists():
        rows = _csv_rows(rej)
        r.check(rows and all((x.get("reason") or "").strip() for x in rows), "Every rejected row has a reason", "add a reason column")
    r.info(f"Reference: {len(clean)} clean, {len(rejected)} rejected, {dups} duplicates removed.")
    return r


def w07_m3():
    r = Report("Computing Core W7 M3: Parsing log lines")
    base = week(7)
    if _need(r, base / "per-minute.csv", "write per-minute.csv"):
        rows = _csv_rows(base / "per-minute.csv")
        r.check(len(rows) >= 100, f"Per-minute series has {len(rows)} rows", "one row per minute with requests")
    f = base / "portal-findings.md"
    if _need(r, f, "write portal-findings.md"):
        t = f.read_text(encoding="utf-8", errors="replace")
        r.check("203.0.113.45" in t, "Password-guessing IP identified", "look for many 401s on POST /login from one IP")
        r.check("198.51.100.77" in t, "Scanner IP identified", "look for many distinct 404 paths from one IP")
        r.check(re.search(r"\b8,?1\d\d\b", t), "Failed-login count reported (about 8,100)", "count POST /login with status 401 from that IP")
    return r


# ---------------- week 8 ----------------
REF_SQL = {
    1: "SELECT name, distance_km FROM routes ORDER BY distance_km DESC",
    2: "SELECT COUNT(*) FROM shipments",
    3: "SELECT shipment_id, shipped_on, weight_kg FROM shipments WHERE weight_kg > 1000 AND shipped_on BETWEEN '2027-04-01' AND '2027-04-30'",
    4: "SELECT status, COUNT(*) FROM shipments GROUP BY status",
    5: "SELECT r.name, SUM(s.fee) FROM shipments s JOIN routes r ON r.route_id = s.route_id GROUP BY r.name",
    6: "SELECT c.name, COUNT(*) n FROM shipments s JOIN customers c ON c.customer_id = s.customer_id GROUP BY c.name ORDER BY n DESC LIMIT 10",
    7: "SELECT r.name, ROUND(AVG(s.weight_kg), 1) FROM shipments s JOIN routes r ON r.route_id = s.route_id GROUP BY r.name",
    8: "SELECT s.shipment_id, c.name, s.fee FROM shipments s JOIN customers c ON c.customer_id = s.customer_id LEFT JOIN payments p ON p.shipment_id = s.shipment_id WHERE p.payment_id IS NULL",
    9: "SELECT shipment_id, COUNT(*) FROM payments GROUP BY shipment_id HAVING COUNT(*) >= 2",
    10: "SELECT s.shipment_id, s.fee, SUM(p.amount), s.fee - SUM(p.amount) FROM shipments s JOIN payments p ON p.shipment_id = s.shipment_id GROUP BY s.shipment_id HAVING SUM(p.amount) < s.fee",
    11: "SELECT name FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM shipments WHERE shipped_on BETWEEN '2027-04-01' AND '2027-04-30')",
    12: "SELECT strftime('%Y-%m', shipped_on), SUM(fee) FROM shipments WHERE shipped_on LIKE '2027-%' GROUP BY 1",
    13: "SELECT route, name, total FROM (SELECT r.name route, c.name name, SUM(s.fee) total, RANK() OVER (PARTITION BY r.name ORDER BY SUM(s.fee) DESC) rk FROM shipments s JOIN routes r ON r.route_id = s.route_id JOIN customers c ON c.customer_id = s.customer_id GROUP BY r.name, c.name) WHERE rk = 1",
    14: "SELECT shipped_on, COUNT(*) FROM shipments WHERE shipped_on BETWEEN '2027-04-01' AND '2027-04-30' GROUP BY shipped_on HAVING COUNT(*) > 30",
    15: "SELECT r.name, ROUND(100.0 * SUM(s.status = 'delivered') / COUNT(*), 1) FROM shipments s JOIN routes r ON r.route_id = s.route_id GROUP BY r.name",
}
REF_SQL_ALT = {10: "SELECT s.shipment_id, s.fee, COALESCE(SUM(p.amount),0), s.fee - COALESCE(SUM(p.amount),0) FROM shipments s LEFT JOIN payments p ON p.shipment_id = s.shipment_id GROUP BY s.shipment_id HAVING COALESCE(SUM(p.amount),0) < s.fee"}


def _canon(rows):
    def cell(v):
        if isinstance(v, float):
            return round(v, 1)
        if isinstance(v, str):
            return v.strip()
        return v
    return sorted((tuple(cell(v) for v in row) for row in rows), key=repr)


def w08_m1():
    r = Report("Computing Core W8 M1: Tables and keys")
    db = week(8) / "kfl.db"
    if not _need(r, db, "run: lil-check seed cc-w08"):
        return r
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        tables = [t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
        r.check(len(tables) >= 4, f"Four or more tables ({len(tables)})", "create customers, routes, shipments, payments")
        fks = sum(len(con.execute(f"PRAGMA foreign_key_list('{t}')").fetchall()) for t in tables)
        r.check(fks >= 3, f"Foreign keys defined ({fks})", "add REFERENCES for customer, route and shipment links")
        sql = " ".join(s or "" for (s,) in con.execute("SELECT sql FROM sqlite_master WHERE type='table'"))
        r.check(sql.upper().count("CHECK") >= 2, "Two or more CHECK constraints", "e.g. CHECK (weight_kg > 0)")
        counts = {t: con.execute(f"SELECT COUNT(*) FROM '{t}'").fetchone()[0] for t in tables}
        r.check(60 in counts.values(), "60 distinct customers loaded (no duplicates)", "insert each customer once")
        r.check(2400 in counts.values(), "2,400 shipments loaded", "one row per shipment_id")
    finally:
        con.close()
    return r


def _split_sql(text):
    parts, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"\s*--\s*(?:Q(?:uestion)?\s*)?(\d{1,2})\b", line, re.I)
        if m:
            cur = int(m.group(1))
            parts[cur] = ""
        elif cur:
            parts[cur] += line + "\n"
    return {k: v.strip().rstrip(";") for k, v in parts.items() if v.strip()}


def w08_m2():
    r = Report("Computing Core W8 M2: SELECT, WHERE and JOIN")
    ans, db = week(8) / "answers.sql", week(8) / "kfl.db"
    if not (_need(r, ans, "save queries in CC/W08/answers.sql with -- Q1 style comments") and _need(r, db, "complete Mission 1 first")):
        return r
    ref_path = Path(tempfile.mkdtemp()) / "ref.db"
    cc_data.reference_db(ref_path)
    ref = sqlite3.connect(ref_path)
    mine = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    right, wrong = 0, []
    try:
        queries = _split_sql(ans.read_text(encoding="utf-8", errors="replace"))
        for q in range(1, 16):
            try:
                got = _canon(mine.execute(queries[q]).fetchall())
                ok = got == _canon(ref.execute(REF_SQL[q]).fetchall()) or (q in REF_SQL_ALT and got == _canon(ref.execute(REF_SQL_ALT[q]).fetchall()))
            except Exception:
                ok = False
            right += ok
            if not ok:
                wrong.append(str(q))
    finally:
        ref.close()
        mine.close()
        shutil.rmtree(ref_path.parent, ignore_errors=True)
    r.check(right >= 13, f"Correct result sets: {right}/15 (need 13)", "re-check questions " + ", ".join(wrong))
    return r


# ---------------- week 9 ----------------
def w09_m1():
    r = Report("Computing Core W9 M1: CIA and risk")
    f = week(9) / "info-items.csv"
    if _need(r, f, "run: lil-check seed cc-w09"):
        key = {row["id"]: row for row in csv.DictReader(io.StringIO(data_bytes("cc-w09-info-items-key.csv").decode()))}
        got = {row["id"]: row for row in _csv_rows(f)}
        right = sum(1 for k, v in key.items() if _norm(got.get(k, {}).get("classification")) == _norm(v["classification"]))
        r.check(right >= 12, f"Classifications correct: {right}/15 (need 12)", "Public, Internal, Confidential or Restricted")
    reg = week(9) / "risk-register.csv"
    if _need(r, reg, "write CC/W09/risk-register.csv"):
        rows = _csv_rows(reg)
        r.check(len(rows) >= 8, f"Eight or more risks ({len(rows)})", "add more entries")
        bad = [i for i, x in enumerate(rows, 2) if not _score_ok(x)]
        r.check(not bad, "Risk = likelihood x impact on every row", "fix rows " + ", ".join(map(str, bad[:5])))
    return r


def _score_ok(row):
    low = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
    try:
        return int(low["likelihood"]) * int(low["impact"]) == int(low["risk"])
    except (KeyError, ValueError):
        return False


def w09_m4():
    r = Report("Computing Core W9 M4: SQL injection fixed")
    f = week(9) / "vulnapp.py"
    if not _need(r, f, "run: lil-check seed cc-w09"):
        return r
    tests = ["' OR '1'='1", "' OR 1=1 --", "x' UNION SELECT name, phone FROM customers --", "Kamara'; DROP TABLE customers; --"]
    code = ("import json,importlib.util\n"
            f"s=importlib.util.spec_from_file_location('v', {str(f)!r}); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
            f"out=[]\nfor t in ['Kamara'] + {tests!r}:\n"
            "    try: out.append(len(m.search_customers(t)))\n    except Exception as e: out.append(-1)\n"
            "out.append(m.DB.execute('SELECT COUNT(*) FROM customers').fetchone()[0])\nprint(json.dumps(out))")
    try:
        rc, out, err = _run_py(code)
        res = json.loads(out.strip().splitlines()[-1])
    except Exception:
        r.check(False, "vulnapp.py imports cleanly", "keep search_customers(name) and DB at module level")
        return r
    r.check(res[0] == 10, f"Normal search still works ({res[0]} results for Kamara)", "keep the LIKE search working with parameters")
    r.check(all(n in (0, -1) for n in res[1:5]), "Injection strings return nothing", "use a parameterised query: WHERE name LIKE ?")
    r.check(res[5] == 60, "Customers table intact after attacks", "never build SQL by pasting input")
    return r


def w10_m4():
    r = Report("Computing Core W10 M4: Reflection")
    f = week(10) / "reflection.md"
    if _need(r, f, "write CC/W10/reflection.md"):
        words = len(f.read_text(encoding="utf-8", errors="replace").split())
        r.check(words >= 120, f"Reflection is substantive ({words} words)", "write at least 120 words")
    return r


def w04_m3():
    from . import pcapng
    r = Report("Computing Core W4 M3: HTTP and TLS")
    base = week(4)
    _need(r, base / "http-notes.md", "write CC/W04/http-notes.md")
    cap = base / "kfl-visit.pcapng"
    if _need(r, cap, "run: lil-check seed cc-w04"):
        b, key = pcapng.kfl_visit()
        r.check(cap.read_bytes() == b, "kfl-visit.pcapng unchanged", "re-seed: do not edit the capture")
    p = base / "pcap-notes.md"
    if not _need(r, p, "write CC/W04/pcap-notes.md"):
        return r
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    _, key = pcapng.kfl_visit()
    for pat, k, desc in [(r"DNS|query", "dns_query", "DNS query"), (r"DNS|answer|response", "dns_answer", "DNS answer"),
                         (r"SYN|handshake", "syn_80", "TCP handshake (port 80)"), (r"GET|HTTP", "http_get", "unencrypted HTTP request"),
                         (r"301|redirect", "http_301", "redirect to HTTPS"), (r"Client ?Hello|SNI", "client_hello", "TLS Client Hello")]:
        n = key[k]
        ok = any(re.search(pat, l, re.I) and re.search(rf"(?<!\d){n}(?!\d)", l) for l in lines)
        r.check(ok, f"{desc}: frame {n}" if ok else f"{desc} with its frame number", "write the frame number on the same line")
    r.check(any("www.kfl.example" in l for l in lines), "Server name (SNI) recorded", "read the server_name extension in the Client Hello")
    return r


CHECKS = {"cc-w01-m1": w01_m1, "cc-w01-m2": w01_m2, "cc-w01-m3": w01_m3, "cc-w02-m2": w02_m2,
          "cc-w03-m1": w03_m1, "cc-w03-m2": w03_m2, "cc-w03-m3": w03_m3, "cc-w04-m1": w04_m1, "cc-w04-m3": w04_m3,
          "cc-w06-m1": w06_m1, "cc-w07-m1": w07_m1, "cc-w07-m3": w07_m3, "cc-w08-m1": w08_m1, "cc-w08-m2": w08_m2,
          "cc-w09-m1": w09_m1, "cc-w09-m4": w09_m4, "cc-w10-m4": w10_m4}

from .cc_checks2 import CHECKS as _CHECKS2  # noqa: E402

CHECKS.update(_CHECKS2)
