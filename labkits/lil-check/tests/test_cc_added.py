import os
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

from lilcheck import cc_checks2 as C, cc_lab

FEE = '''
BASE_FEE = {"Bo": 450, "Kenema": 600, "Makeni": 380, "Port Loko": 300}
def calculate_fee(route, weight_kg, urgent):
    if route not in BASE_FEE or weight_kg <= 0 or weight_kg > 1000:
        raise ValueError("refused")
    fee = BASE_FEE[route] + max(0.0, weight_kg - 20) * 15
    if urgent:
        fee *= 1.25
    import math
    return int(math.floor(fee + 0.5))
'''
DAY_FEES = '''
from fee import calculate_fee
def route_totals(ds):
    out = {}
    for d in ds:
        out[d["route"]] = out.get(d["route"], 0) + calculate_fee(d["route"], d["weight_kg"], d["urgent"])
    return out
def heavy_deliveries(ds):
    return [d["id"] for d in ds if d["weight_kg"] > 500]
def summary_lines(ds):
    t = route_totals(ds)
    return [f"{k}: {v}" for k, v in t.items()] + [f"Grand total: {sum(t.values())}"]
'''
TEST_DAY = '''
import pytest
from day_fees import route_totals, heavy_deliveries
def test_all():
    assert route_totals([]) == {}
    assert heavy_deliveries([]) == []
    assert heavy_deliveries([{"id": "A", "route": "Bo", "weight_kg": 501, "urgent": False}]) == ["A"]
    assert heavy_deliveries([{"id": "A", "route": "Bo", "weight_kg": 500, "urgent": False}]) == []
    assert route_totals([{"id": "A", "route": "Bo", "weight_kg": 10, "urgent": False}]) == {"Bo": 450}
    assert route_totals([{"id": "A", "route": "Bo", "weight_kg": 30, "urgent": False}]) == {"Bo": 600}
    with pytest.raises(ValueError):
        route_totals([{"id": "A", "route": "X", "weight_kg": 10, "urgent": False}])
'''
REPORT = '''
import argparse, re, sys
from collections import Counter
from datetime import datetime
from pathlib import Path
def main():
    p = argparse.ArgumentParser(description="Daily courier report")
    p.add_argument("date")
    a = p.parse_args()
    try:
        datetime.strptime(a.date, "%Y-%m-%d")
    except ValueError:
        print("bad date", file=sys.stderr); return 2
    logs = Path.home() / "LIL" / "CC" / "W03" / "courier-logs"
    if not logs.is_dir():
        print("log folder missing", file=sys.stderr); return 1
    errors, ips = 0, Counter()
    for f in sorted(logs.rglob("*.log")):
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.startswith(a.date):
                continue
            errors += " ERROR " in line
            m = re.search(r"login failed.*ip=(\\S+)", line)
            if m: ips[m.group(1)] += 1
    top = max(ips.items(), key=lambda kv: (kv[1], kv[0]))[0] if ips else "none"
    out = Path("reports"); out.mkdir(exist_ok=True)
    (out / f"report-{a.date}.txt").write_text(f"errors: {errors}\\ntop failed-login ip: {top}\\n", encoding="utf-8")
    return 0
sys.exit(main())
'''
TRACK = '''
import argparse, csv, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
p = argparse.ArgumentParser(); p.add_argument("--now"); p.add_argument("--live", action="store_true"); a = p.parse_args()
now = datetime.strptime(a.now, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
rows = []
for f in sorted(Path("api-samples").glob("*.json")):
    try:
        sh = json.loads(f.read_text())["shipment"]; last = max(sh["events"], key=lambda e: e["time"])
    except (KeyError, ValueError):
        print(f"error file: {f.stem}"); continue
    t = datetime.strptime(last["time"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    rows.append([sh["id"], last["status"], last["location"]["city"], last["time"], f"{(now - t).total_seconds() / 3600:.1f}"])
with open("tracking.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["shipment_id", "status", "last_city", "last_scan_utc", "hours_since_scan"]); w.writerows(rows)
if a.live:
    import urllib.request
    token = os.environ["COURIER_TOKEN"]
    try:
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8765/", headers={"Authorization": "Bearer " + token}), timeout=10)
    except Exception as e:
        code = getattr(e, "code", None)
        print("401: bad token" if code == 401 else "429: slow down" if code == 429 else str(e))
'''
SMALL = '''
import argparse, sqlite3
p = argparse.ArgumentParser(); p.add_argument("--db"); p.add_argument("--from", dest="f"); p.add_argument("--to"); a = p.parse_args()
con = sqlite3.connect(a.db)
rows = con.execute("SELECT customer_id, COUNT(*), SUM(fee) FROM shipments WHERE shipped_on BETWEEN ? AND ? GROUP BY customer_id", (a.f, a.to)).fetchall()
small = sorted(rows, key=lambda x: (x[2], x[0]))[: len(rows) // 4]
print(f"small customers: {len(small)}")
print(f"revenue share: {100 * sum(x[2] for x in small) / sum(x[2] for x in rows):.1f}%")
'''


class CC(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, n, name, text):
        p = cc_lab.week(n) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text), encoding="utf-8")

    def test_w06(self):
        self.w(6, "fee.py", FEE)
        self.w(6, "day_fees.py", DAY_FEES)
        self.w(6, "test_day_fees.py", TEST_DAY)
        self.assertTrue(C.w06_m2().passed, C.w06_m2().render())
        self.w(6, "day_fees.py", DAY_FEES.replace("> 500", ">= 500"))
        self.assertFalse(C.w06_m2().passed)
        self.w(6, "report.py", REPORT)
        self.w(6, "test_report.py", "def test_x():\n    assert True\n")
        self.assertTrue(C.w06_m3().passed, C.w06_m3().render())

    def test_w07_w08(self):
        cc_lab.seed_w07()
        self.w(7, "tracking.py", TRACK)
        self.assertTrue(C.w07_m2().passed, C.w07_m2().render())
        self.w(8, "small_customers.py", SMALL)
        self.w(8, "small-customers-brief.md", "Definition: quarter.\n| a | b |\n|---|---|\n| 1 | 2 |\nCaveats: two.\nRecommendation: keep.\n")
        self.assertTrue(C.w08_m3().passed, C.w08_m3().render())
        self.w(8, "small_customers.py", SMALL.replace("// 4", "// 3"))
        self.assertFalse(C.w08_m3().passed)

    @unittest.skipUnless(shutil.which("git"), "needs git")
    def test_git_and_module1(self):
        repo = cc_lab.week(5) / "kfl-tools"
        repo.mkdir(parents=True)
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org"}
        g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, env=env, capture_output=True)
        g("init", "-q", "-b", "main")
        files = {"sysinfo.sh": "#!/usr/bin/env bash\n# Usage: sysinfo.sh [--help]\necho ok\n", "report.sh": "#!/usr/bin/env bash\n# Usage: report.sh DATE (--help)\necho r\n",
                 "baseline.sh": "#!/usr/bin/env bash\n# Usage: baseline.sh --help\necho b\n", "netcheck.py": "import argparse\nargparse.ArgumentParser().parse_args()\n",
                 ".gitignore": "reports/\n*.log\n.env\n"}
        for n, t in files.items():
            (repo / n).write_text(t)
            g("add", n); g("commit", "-qm", f"Add {n}")
        (repo / "bad.txt").write_text("oops\n"); g("add", "bad.txt"); g("commit", "-qm", "Add bad file")
        g("revert", "--no-edit", "HEAD")
        self.assertTrue(C.w05_m1().passed, C.w05_m1().render())
        g("checkout", "-qb", "add-top-ip"); (repo / "report.sh").write_text(files["report.sh"] + "echo top-ip\n"); g("commit", "-qam", "Add top IP section")
        g("checkout", "-q", "main"); g("checkout", "-qb", "add-makeni"); (repo / "report.sh").write_text(files["report.sh"] + "echo makeni\n"); g("commit", "-qam", "Add Makeni")
        g("checkout", "-q", "main"); g("merge", "--no-ff", "-q", "-m", "Merge pull request #1 from me/add-makeni", "add-makeni")
        g("checkout", "-q", "add-top-ip")
        subprocess.run(["git", "-C", str(repo), "merge", "-q", "main"], env=env, capture_output=True)
        (repo / "report.sh").write_text(files["report.sh"] + "echo makeni\necho top-ip\n"); g("add", "report.sh"); g("commit", "-qm", "Merge branch 'main' into add-top-ip")
        g("checkout", "-q", "main"); g("merge", "--no-ff", "-q", "-m", "Merge pull request #2 from me/add-top-ip", "add-top-ip")
        readme = "# kfl-tools\n## What it is\n## Requirements\n## Install\n## Usage\n## Configuration\n## Safety notes\n## Troubleshooting\n## Contributing\n## Licence and owner\n"
        (repo / "README.md").write_text(readme); (repo / "LICENSE").write_text("MIT"); (repo / "CHANGELOG.md").write_text("v1")
        (repo / "docs").mkdir(); (repo / "docs" / "how-i-tested.md").write_text("tested")
        g("add", "."); g("commit", "-qm", "Add docs")
        cwd = os.getcwd()
        try:
            os.chdir(repo)
            self.assertTrue(C.w05_m2().passed, C.w05_m2().render())
            r = C.module1()
            self.assertTrue(r.passed or not shutil.which("shellcheck"), r.render())
            (repo / "cfg.ini").write_text("password = Hunter2Secret\n"); g("add", "."); g("commit", "-qm", "Add config")
            self.assertFalse(C.module1().passed)
        finally:
            os.chdir(cwd)

    def test_text_checks(self):
        self.w(10, "law-answers.md", "## Case 1\ns.33\n## Case 2\ns.35\n## Case 3\nNone: authorised.\n## Case 4\ns.36\n## Case 5\ns.38\n## Case 6\nsection 37\n")
        self.w(10, "code-of-conduct.md", "\n".join(f"{i}. rule" for i in range(1, 6)) + "\n6. Access only what I need to know\n7. No testing without written permission\n"
               "8. Never copy data to a personal device\n9. Report mistakes at once\n10. Protect passwords and use MFA\n")
        self.assertTrue(C.w10_m1().passed, C.w10_m1().render())
        self.w(10, "law-answers.md", "## Case 1\ns.34\n## Case 2\ns.33\n")
        self.assertFalse(C.w10_m1().passed)
        self.w(4, "dns-answers.md", "## Case 1\nstale manual entry on the router\n## Case 2\nno MX record\n## Case 3\nexpired registration\n")
        self.w(4, "dns-lookups.md", "dig A x\ndig AAAA x\ndig MX x\ndig TXT x\ndig NS x\ndig @1.1.1.1 x\n")
        self.assertTrue(C.w04_m2().passed, C.w04_m2().render())

    def test_capstone_reference_solution(self):
        repo = cc_lab.week(5) / "kfl-tools"
        repo.mkdir(parents=True)
        (repo / ".git").mkdir()
        ref = Path(C.__file__)
        (repo / "kfl_daily.py").write_text(textwrap.dedent(f'''
            import argparse, json, sys, tomllib
            from datetime import date
            sys.path.insert(0, {str(ref.parent.parent)!r})
            from lilcheck import cc_checks2 as C
            p = argparse.ArgumentParser(description="kfl-daily"); p.add_argument("--date"); p.add_argument("--config"); p.add_argument("--out")
            a = p.parse_args()
            try:
                date.fromisoformat(a.date)
            except ValueError:
                sys.exit(2)
            cfg = tomllib.load(open(a.config, "rb"))
            res = C.ref_capstone(a.date, cfg["data"]["db"])
            res.update(health="unavailable", housekeeping={{"disk_free_pct": 50}})
            for ext in ("md", "html"):
                open(f"{{a.out}}/daily-{{a.date}}.{{ext}}", "w").write("report")
            json.dump(res, open(f"{{a.out}}/daily-{{a.date}}.json", "w"))
            sys.exit(1 if any(v == "unavailable" for k, v in res.items() if k != "health") else 0)
        '''))
        r = C.capstone()
        failed = [l for l in r.render().splitlines() if "FAIL" in l]
        section_fails = [l for l in failed if "section correct" in l or "exit code" in l or "JSON" in l or "--help" in l or "Bad date" in l]
        self.assertEqual(section_fails, [], r.render())


if __name__ == "__main__":
    unittest.main()
