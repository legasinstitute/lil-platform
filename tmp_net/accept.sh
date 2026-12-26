# file: accept.sh
# Capstone acceptance test. It knows your network only through hosts.csv and policy.csv, so it works on any design.
# hosts.csv: name,address      policy.csv: from,to,proto(tcp|icmp),port,want(open|shut),why
source ./lab.sh
python3 - "$@" <<'T'
import csv, subprocess as s, sys
from concurrent.futures import ThreadPoolExecutor
H = {r["name"]: r["address"] for r in csv.DictReader(open("hosts.csv"))}; rows = list(csv.DictReader(open("policy.csv")))
def probe(r):
    dst = H.get(r["to"], r["to"]); base = ["ip", "netns", "exec", f"kfl-{r['from']}"]
    cmd = base + (["ping", "-c2", "-i0.2", "-W1", dst] if r["proto"] == "icmp" else ["nc", "-z", "-w2", dst, r["port"]])
    return s.run(cmd, capture_output=True).returncode == 0
with ThreadPoolExecutor(12) as ex: got = list(ex.map(probe, rows))
bad = 0
for r, g in zip(rows, got):
    ok = g == (r["want"] == "open"); bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {r['from']} -> {r['to']} {r['proto']}/{r['port'] or '-'}  {'open' if g else 'shut'}  {r['why']}")
if sum(r["want"] == "shut" for r in rows) < len(rows) / 3: bad += 1; print("FAIL  fewer than a third of the tests prove that something is blocked")
print(f"{len(rows)} tests, {bad} failed"); sys.exit(bool(bad))
T
