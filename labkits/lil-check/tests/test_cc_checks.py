import csv
import io
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from lilcheck import cc_checks as cc, cc_data, cc_lab
from lilcheck.paths import data_bytes

REPORT_SH = r'''#!/usr/bin/env bash
set -euo pipefail
day="${1:-}"
if [[ ! "$day" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then echo "Usage: report.sh YYYY-MM-DD" >&2; exit 2; fi
logs="$HOME/LIL/CC/W03/courier-logs"
out="$HOME/reports/report-$day.txt"
mkdir -p "$(dirname "$out")"
errors=$(grep -rh "^$day" "$logs" | grep -c " ERROR " || true)
top=$(grep -rh "^$day" "$logs" | grep "login failed" | grep -oE "ip=[0-9.]+" | sort | uniq -c | sort -rn | head -1 || true)
{ echo "Report $day"; echo "ERROR lines: $errors"; echo "Top failed-login IP: $top"; } > "$out"
'''

FIXED_FEE = '''
BASE = {"Bo": 450, "Kenema": 600, "Makeni": 380, "Port Loko": 300}
from decimal import Decimal, ROUND_HALF_UP
def calculate_fee(route, weight_kg, urgent):
    if route not in BASE or not (0 < weight_kg <= 1000):
        raise ValueError("bad input")
    f = Decimal(BASE[route]) + max(Decimal(str(weight_kg)) - 20, 0) * 15
    if urgent:
        f *= Decimal("1.25")
    return int(f.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
'''


class CC(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def ok(self, fn):
        rep = fn()
        self.assertTrue(rep.passed, rep.render())

    def fill(self, path, keyname, mapping):
        key = {r["id"]: r for r in csv.DictReader(io.StringIO(data_bytes(keyname).decode()))}
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        for row in rows:
            row.update(mapping(key[row["id"]]))
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    def test_w01_puzzle(self):
        cc_lab.seed_w01()
        self.fill(cc.week(1) / "process-puzzle.csv", "cc-w01-process-puzzle.csv", lambda k: {"verdict": k["key"], "evidence": "path and signer checked"})
        self.ok(cc.w01_m2)

    def test_w03_organise_and_search(self):
        cc_lab.seed_w03()
        base = cc.week(3) / "courier-logs"
        for p in list(base.iterdir()):
            first = p.read_text().split("\n", 1)[0]
            if p.name.startswith("courier-errors"):
                dest = base / "errors" / p.name
            else:
                d = first[:10]
                dest = base / "by-month" / d[:7] / f"courier-{d}.log"
            dest.parent.mkdir(parents=True, exist_ok=True)
            p.rename(dest)
        self.ok(cc.w03_m1)
        lines = [l for t in cc_data.courier_logs().values() for l in t.splitlines() if l.startswith("2027-02-14") and "login failed" in l]
        (cc.week(3) / "feb14-failed-logins.txt").write_text("\n".join(lines) + "\n")
        (cc.week(3) / "answers-m2.md").write_text("Top IP 203.0.113.45\n" + "grep x | sort | uniq -c | sort -rn | head\n" * 3)
        self.ok(cc.w03_m2)

    @unittest.skipUnless(shutil.which("bash") and sys.platform != "win32", "needs bash")
    def test_w03_script(self):
        (cc.week(3)).mkdir(parents=True)
        (cc.week(3) / "report.sh").write_text(REPORT_SH)
        rep = cc.w03_m3()
        self.assertNotIn("FAIL  Bad date", rep.render())
        self.assertNotIn("FAIL  ERROR count", rep.render())
        self.assertNotIn("FAIL  Top failed", rep.render())

    def test_w04_subnets(self):
        cc_lab.seed_w04()
        self.fill(cc.week(4) / "subnet-quiz.csv", "cc-w04-subnet-quiz-key.csv", lambda k: {c: k[c] for c in ("network", "broadcast", "first_usable", "last_usable", "usable_hosts")})
        (cc.week(4) / "makeni-plan.md").write_text("Staff 10.20.1.0/24, printers 10.20.2.0/26, cameras 10.20.3.0/26, guests 10.20.10.0/24")
        self.ok(cc.w04_m1)
        (cc.week(4) / "makeni-plan.md").write_text("10.20.1.0/24 10.20.1.128/25 10.20.3.0/26 10.20.10.0/24")
        self.assertFalse(cc.w04_m1().passed)

    def test_w06_fee(self):
        cc_lab.seed_w06()
        (cc.week(6) / "fee.py").write_text(FIXED_FEE)
        self.ok(cc.w06_m1)
        (cc.week(6) / "fee.py").write_text(FIXED_FEE.replace('Decimal("1.25")', 'Decimal("1.2")'))
        self.assertFalse(cc.w06_m1().passed)

    def test_w07_clean(self):
        cc_lab.seed_w07()
        clean, rejected, _ = cc.ref_clean()
        with (cc.week(7) / "clean.csv").open("w", newline="") as f:
            w = csv.writer(f); w.writerow(["shipment_id", "date", "route", "weight_kg"]); w.writerows(clean)
        with (cc.week(7) / "rejected.csv").open("w", newline="") as f:
            w = csv.writer(f); w.writerow(["shipment_id", "reason"]); w.writerows([(x, "invalid") for x in rejected])
        self.ok(cc.w07_m1)
        self.assertEqual(len(rejected), 8)

    def test_w08_sql(self):
        cc_lab.seed_w08()
        (cc.week(8) / "kfl.db").unlink()
        cc_data.reference_db(cc.week(8) / "kfl.db")
        self.ok(cc.w08_m1)
        (cc.week(8) / "answers.sql").write_text("".join(f"-- Q{q}\n{sql};\n\n" for q, sql in cc.REF_SQL.items()))
        self.ok(cc.w08_m2)
        con = sqlite3.connect(cc.week(8) / "kfl.db")
        self.assertGreater(len(con.execute(cc.REF_SQL[14]).fetchall()), 0)
        con.close()

    def test_w09(self):
        cc_lab.seed_w09()
        self.fill(cc.week(9) / "info-items.csv", "cc-w09-info-items-key.csv", lambda k: {"classification": k["classification"], "cia_most_at_risk": k["cia_most_at_risk"]})
        with (cc.week(9) / "risk-register.csv").open("w", newline="") as f:
            w = csv.writer(f); w.writerow(["asset", "likelihood", "impact", "risk"])
            w.writerows([(f"asset {i}", 3, 4, 12) for i in range(8)])
        self.ok(cc.w09_m1)
        self.assertFalse(cc.w09_m4().passed)  # shipped vulnerable
        app = cc.week(9) / "vulnapp.py"
        app.write_text(app.read_text().replace(
            "q = f\"SELECT name, phone FROM customers WHERE name LIKE '%{name}%'\"   # VULNERABLE\n    return DB.execute(q).fetchall()",
            "return DB.execute(\"SELECT name, phone FROM customers WHERE name LIKE ?\", (f\"%{name}%\",)).fetchall()"))
        self.ok(cc.w09_m4)


if __name__ == "__main__":
    unittest.main()
