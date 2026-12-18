"""Computing Core: seeds and local practice services. Files go to Documents/LIL/CC/W0n."""
import json
import os
import secrets
import sqlite3
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import cc_data
from .paths import data_bytes, lil_home, load

LOCAL = "127.0.0.1"


def week(n):
    return lil_home() / "CC" / f"W{n:02d}"


def _write(base, name, data, made):
    p = base / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        return
    p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
    made.append(name)


def _copy(n, names):
    """Copy bundled learner files for week n (never answer keys or build specs)."""
    base, made = week(n), []
    for name in names:
        _write(base, name, data_bytes(f"cc-w{n:02d}-{name}"), made)
    return base, made


def _done(base, made):
    return f"{base}: created {', '.join(made[:8])}{' ...' if len(made) > 8 else ''}" if made else f"{base}: files already there"


SYSINFO_SH = """#!/usr/bin/env bash
# Prints CPU, memory and disk facts. Reads only; changes nothing.
echo "== CPU =="; lscpu | grep -E 'Model name|^CPU\\(s\\)|Thread|Core'
echo "== Memory =="; free -h
echo "== Disks (ROTA 1 = spinning disk) =="; lsblk -d -o NAME,ROTA,SIZE,MODEL
echo "== Free space =="; df -h /
"""
SYSINFO_PS1 = """# Prints CPU, memory and disk facts. Reads only; changes nothing.
Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors
Get-CimInstance Win32_ComputerSystem | Select-Object @{n='RAM_GB';e={[math]::Round($_.TotalPhysicalMemory/1GB,1)}}
Get-PhysicalDisk | Select-Object FriendlyName, MediaType, @{n='Size_GB';e={[math]::Round($_.Size/1GB)}}
Get-PSDrive C | Select-Object @{n='Free_GB';e={[math]::Round($_.Free/1GB)}}
"""


def seed_w01():
    base, made = _copy(1, ["slow-cases.md"])
    _write(base, "sysinfo.sh", SYSINFO_SH, made)
    _write(base, "sysinfo.ps1", SYSINFO_PS1, made)
    puzzle = data_bytes("cc-w01-process-puzzle.csv").decode().splitlines()
    _write(base, "process-puzzle.csv", "\n".join(l.rsplit(",", 1)[0] + ",verdict,evidence" if i == 0 else l.rsplit(",", 1)[0] + ",,"
                                                  for i, l in enumerate(puzzle) if l) + "\n", made)
    for d in load("cc-w01-dashboards-spec.json")["dashboards"]:
        shown = {k: v for k, v in d.items() if k not in ("key", "id")}
        _write(base, f"dashboards/{d['id']}.txt", "Dashboard reading (practice, invented):\n" + "\n".join(f"  {k}: {v}" for k, v in shown.items()) + "\n", made)
        from .dashboards import render
        _write(base, f"dashboards/{d['id']}.svg", render(d), made)
    return _done(base, made)


def seed_w02():
    base, made = week(2), []
    _write(base, "practice-tree.sh", """#!/usr/bin/env bash
# Run INSIDE your Linux lab only, with: sudo bash practice-tree.sh   (read every line first)
set -euo pipefail
mkdir -p /srv/kfl/payroll /srv/kfl/schedules
echo "Created /srv/kfl/payroll and /srv/kfl/schedules. Now create groups, users and permissions yourself (see the Mission)."
""", made)
    return _done(base, made)


def seed_w03():
    base, made = week(3), []
    for name, text in cc_data.courier_logs().items():
        _write(base, f"courier-logs/{name}", text, made)
    return f"{base}/courier-logs: {len(made)} log files created" if made else _done(base, made)


def seed_w04():
    base, made = _copy(4, ["subnet-quiz.csv", "dns-cases.md", "api-responses.txt", "incident-note-template.md"])
    for c in load("cc-w04-net-cases-spec.json")["cases"]:
        shown = {k: v for k, v in c.items() if k != "key"}
        _write(base, f"net-cases/case-{c['id']}.txt", "\n".join(f"{k}: {v}" for k, v in shown.items()) + "\n", made)
    from . import pcapng
    _write(base, "kfl-visit.pcapng", pcapng.kfl_visit()[0], made)
    return _done(base, made)


def seed_w06():
    return _done(*_copy(6, ["fee-rules.md", "fee.py", "fee-cases.csv", "day-sheet.py"]))


def seed_w07():
    base, made = week(7), []
    _write(base, "shipments-export.csv", cc_data.shipments_export(), made)
    for name, text in cc_data.api_samples().items():
        _write(base, f"api-samples/{name}", text, made)
    _write(base, "logs/portal-access.log", cc_data.portal_log(), made)
    return _done(base, made)


def seed_w08():
    base, made = _copy(8, ["questions.md"])
    _write(base, "flat-shipments.csv", cc_data.flat_shipments(), made)
    db = base / "kfl.db"
    if not db.exists():
        sqlite3.connect(db).close()
        made.append("kfl.db (empty)")
    return _done(base, made)


def seed_w09():
    base, made = _copy(9, ["info-items.csv", "crypto-exercises.md", "incidents.md"])
    accts = load("cc-w09-messy-accounts-spec.json")["accounts"]
    script = ["#!/usr/bin/env bash", "# Run INSIDE your Linux lab only: sudo bash messy-accounts.sh  (creates practice users kfl-*)",
              "set -euo pipefail", "for g in finance approvers managers operations; do getent group $g >/dev/null || groupadd $g; done"]
    for a in accts:
        groups = ",".join(a["groups"])
        script.append(f"id {a['user']} >/dev/null 2>&1 || useradd -m -s /bin/bash {'-G ' + groups if groups else ''} {a['user']}")
    script.append('echo "Practice accounts created. Review them with getent, id and lastlog."')
    _write(base, "messy-accounts.sh", "\n".join(script) + "\n", made)
    for name in ("a.txt", "b.txt", "c.txt", "msg.txt", "report.txt"):
        _write(base, f"crypto/{name}", f"Practice file {name} for LIL crypto exercises.\n", made)
    _write(base, "vulnapp.py", VULNAPP_SRC, made)
    return _done(base, made)


def seed_w10():
    base, made = _copy(10, ["law-cases.md", "tickets.md", "change-record-template.md", "incident-sim.md", "capstone-brief.md"])
    cap = base / "capstone"
    for name, text in cc_data.courier_logs().items():
        _write(cap, f"logs/{name}", text, made)
    for name, text in cc_data.api_samples().items():
        _write(cap, f"api-samples/{name}", text, made)
    if not (cap / "kfl.db").exists():
        cc_data.reference_db(cap / "kfl.db")
        made.append("capstone/kfl.db")
    _write(cap, "ci.yml", CAPSTONE_CI, made)
    return _done(base, made)


SEEDS = {f"cc-w{n:02d}": f for n, f in [(1, seed_w01), (2, seed_w02), (3, seed_w03), (4, seed_w04), (6, seed_w06),
                                       (7, seed_w07), (8, seed_w08), (9, seed_w09), (10, seed_w10)]}

CAPSTONE_CI = """# Starter GitHub Actions workflow for the capstone. Copy to .github/workflows/ci.yml in your repository.
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: python -m pytest -q
"""

# ---------------- practice services (127.0.0.1 only) ----------------
VULNAPP_SRC = '''"""Practice customer lookup app. DELIBERATELY VULNERABLE to SQL injection. Runs on 127.0.0.1 only.
Run with: python3 vulnapp.py   then open http://127.0.0.1:8766/?name=Kamara
Your task: fix search_customers() with a parameterised query and add input validation."""
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

DB = sqlite3.connect(":memory:", check_same_thread=False)
DB.execute("CREATE TABLE customers (name TEXT, phone TEXT)")
DB.executemany("INSERT INTO customers VALUES (?, ?)",
               [(f"Customer {i:02d} {s}", "+232 00 000 %03d" % i) for i, s in
                enumerate(["Kamara", "Sesay", "Conteh", "Bangura", "Koroma", "Jalloh"] * 10, 1)])


def search_customers(name):
    q = f"SELECT name, phone FROM customers WHERE name LIKE '%{name}%'"   # VULNERABLE
    return DB.execute(q).fetchall()


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        name = parse_qs(urlparse(self.path).query).get("name", [""])[0]
        try:
            rows = search_customers(name)
            body = "\\n".join(f"{n}\\t{p}" for n, p in rows) or "no results"
            code = 200
        except Exception as e:                       # noqa: BLE001
            body, code = f"error: {e}", 400
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())


if __name__ == "__main__":
    print("Practice app on http://127.0.0.1:8766  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8766), H).serve_forever()
'''


def busy(memory=False, seconds=60):
    """Spin one core (and optionally hold about 500 MB) so learners can find it in their tools."""
    print(f"lil-check busy: PID {os.getpid()} for {seconds} s. Find it in Task Manager, top or htop, then stop it by PID.")
    hold = bytearray(500 * 1024 * 1024) if memory else None
    end = time.time() + seconds
    x = 0
    while time.time() < end:
        x = (x * 31 + 7) % 1000003
    del hold
    return 0


def serve_api(port=8765, per_minute=30):
    token = secrets.token_urlsafe(16)
    samples = cc_data.api_samples()
    hits = []

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, obj, extra=None):
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(json.dumps(obj).encode())

        def do_GET(self):
            now = time.time()
            hits[:] = [t for t in hits if now - t < 60] + [now]
            if self.headers.get("Authorization") != f"Bearer {token}":
                return self._send(401, {"error": "unauthorized"})
            if len(hits) > per_minute:
                return self._send(429, {"error": "rate_limited"}, {"Retry-After": "30"})
            sid = urlparse(self.path).path.rsplit("/", 1)[-1]
            body = samples.get(f"track-{sid}.json")
            if body is None or "error" in json.loads(body):
                return self._send(404, {"error": "not_found"})
            return self._send(200, json.loads(body))

    print(f"Practice courier API on http://{LOCAL}:{port}/v2/shipments/KFL-1001")
    print(f"Practice token (set it as COURIER_TOKEN; it changes each start): {token}")
    print(f"Rate limit: {per_minute} requests per minute. Ctrl+C to stop.")
    ThreadingHTTPServer((LOCAL, port), H).serve_forever()
