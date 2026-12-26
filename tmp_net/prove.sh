# file: prove.sh
# Build the six zones, load the generated firewall, then test EVERY pair of zones on EVERY port of interest.
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
python3 matrix2nft.py zones.csv matrix.csv > /tmp/seg.nft
router fw
while IFS=, read -r z i s; do s=${s%$'\r'}; net=${s%.0/24}
  node $z; wire $z eth0 fw $i; addr fw $i $net.1/24; addr $z eth0 $net.10/24; gw $z $net.1
  for p in 22 443 5432; do run $z python3 -c "import socket,time
s=socket.create_server(('',$p))
while 1: s.accept()[0].close()" >/dev/null 2>&1 & done
done < <(tail -n +2 zones.csv)
run fw nft -f /tmp/seg.nft; sleep 2
python3 - <<'T'
import csv, subprocess, itertools, sys
from concurrent.futures import ThreadPoolExecutor
z = {r["zone"]: r["subnet"].replace("0/24", "10") for r in csv.DictReader(open("zones.csv"))}
allowed = {(r["from"], r["to"], r["port"]) for r in csv.DictReader(open("matrix.csv"))}
def probe(c):
    a, b, p = c
    return c, subprocess.run(["ip", "netns", "exec", f"kfl-{a}", "nc", "-z", "-w1", z[b], p], capture_output=True).returncode == 0
cases = [(a, b, p) for a, b in itertools.permutations(z, 2) for p in ("22", "443", "5432")]
with ThreadPoolExecutor(16) as ex: res = dict(ex.map(probe, cases))
wrong = [c for c in cases if res[c] != (c in allowed)]
print(f"{len(cases)} flows tested: {sum(res.values())} open, {len(cases) - sum(res.values())} blocked, {len(wrong)} not as designed")
for c in wrong: print("FAIL", *c, "is", "open" if res[c] else "blocked")
sys.exit(bool(wrong))
T
