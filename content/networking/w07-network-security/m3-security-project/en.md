---
id: m3-security-project
lang: en
title: "Project: secure KFL's network and test it"
minutes: 270
outcomes:
  - "Implement a full segmentation policy and prove every flow, allowed and denied."
  - "Test the test, by planting faults it must find."
  - "Handle a policy change through review, generation and proof."
  - "Report residual risk honestly."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Prove it

Last year a consultant told us the network was "segmented in line with best practice". Nobody tested it. In March we found the warehouse could reach finance on *every* port, because of one rule from 2019.

I do not want an assurance. I want evidence — for every pair of zones, allowed and denied — that a machine can repeat every night.

## Before you begin

This is the week-seven capstone. It uses `lab.sh`, and `matrix2nft.py`/`zones.csv`/`matrix.csv` from m2. You need root, namespaces, `nftables` and `nc` (netcat).

```console
$ mkdir -p ~/lil/net/w07-project && cd ~/lil/net/w07-project
$ ls lab.sh matrix2nft.py zones.csv matrix.csv >/dev/null 2>&1 && echo "prereqs present" || echo "bring m2's files here"
$ command -v nft nc >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **the denied flows are the ones worth proving, and a test that has never failed has not proved it can.** Six zones make 30 ordered pairs; three ports each make 90 flows, of which your matrix allows six — so 84 must be shown *blocked*, and those are the whole point. But "blocked" lies in three ways (nothing was listening, the test ran from the wrong place, or the tester itself is wrong), so you will run a listener on every port in every zone, probe from inside each zone, and then **test the test** by planting a hole and confirming it is caught. Evidence you trust is evidence that has failed when it should.

## Concept

### The size of "every"

| Zones | Ordered pairs | × 3 ports | Allowed by matrix | Must prove blocked |
|---|---|---|---|---|
| 6 | 30 | 90 | 6 | 84 |
| 8 | 56 | 168 (×3) | varies | the rest |

No person does 84 checks by hand each week — and none needs to, once it is a script that runs in under a minute.

### Three ways a firewall test can lie

| The lie | Why it happens | The fix |
|---|---|---|
| "blocked" but nothing was listening | the target has no service on that port | run a listener on *every* tested port in every zone |
| ran from the wrong place | tested from your desk, not inside the zone | start each probe inside its zone's namespace |
| the tester is wrong | the harness has a bug | open a hole on purpose and confirm it is reported |

The third is the habit of a mature engineer: a test that has never failed has not yet proved it can fail.

### Change, properly

A new flow follows a fixed path: request with a reason → line in the matrix → review → generation → automatic lab proof → deployment → automatic production proof → record. If the lab proves all 90 flows in under a minute, there is no excuse to skip it.

## Watch it done

```console
$ bash prove.sh
90 flows tested: 6 open, 84 blocked, 0 not as designed
```

Then Aminata plants a hole and runs only the test part:

```console
$ sudo ip netns exec kfl-fw nft insert rule inet seg forward iifname v20 oifname v50 accept
$ sudo bash testonly.sh
90 flows tested: 9 open, 81 blocked, 3 not as designed
FAIL warehouse finance 22 is open
FAIL warehouse finance 443 is open
FAIL warehouse finance 5432 is open
```

"There is our 2019 rule, found in seconds. *Now* I believe the first result — because I have watched the test fail when it should."

## Lab

### Part A. Prove the design

1. Put `lab.sh`, `matrix2nft.py`, `zones.csv` and `matrix.csv` in one folder with the prover. It builds the six zones, runs a listener on each port in each, loads the generated firewall, and probes every pair on every port, comparing the result with the matrix.

Save this as `prove.sh`:

```bash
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
```

Split the Python part into a `testonly.sh` so you can re-test without rebuilding.

### Part B. Test the test

2. **Plant three faults** and confirm each is reported: an extra accept rule, a *missing* rule (delete an allowed flow — it should now report a wanted-open flow as blocked), and a rule with the wrong mask (`/16` for `/24`). If any goes unreported, improve the test. **Try it yourself:** predict, for the wrong-mask fault, how many flows flip and in which direction before you run it.
3. **Extend to UDP** (DNS). Explain why "blocked" is harder to prove for UDP — silence can mean blocked *or* simply no reply — and use a service that answers so the probe can tell them apart.

### Part C. Edge, self-protection, change, report

4. **Add the internet edge.** Join this with the DMZ and NAT of m1 so one ruleset covers inside, DMZ and outside; add those tests.
5. **Protect the firewall itself.** Only mgmt may reach its SSH port; rate-limit ping; log drops with a limit. Test all of it.
6. **Run the change process.** Logistics asks: "Scanners need to print labels on the new printer in the staff zone, today." Take it from request to proof — and decide whether the request is even right (should the printer be in the staff zone at all, or a printing zone?).
7. **Automate** the proof in GitHub Actions on every change to the matrix (an Ubuntu runner allows sudo and namespaces).
8. **Write the security report:** scope, method, results with date and version, exceptions with owners and end dates, what was **not** tested, and the three greatest remaining risks.

## Common mistakes

- Celebrating "all blocked" when the network was simply down — always include flows that must be *open*.
- Testing with ping only; your rules are about ports.
- Fixing a failed test by editing the firewall by hand — fix the matrix and regenerate.
- A report with no "not tested" section; readers assume you tested everything.

## Go deeper

Testing shows what happens for the packets you tried; **formal analysis** shows what happens for *all* packets. Tools such as Batfish read firewall configs, build a mathematical model, and answer "is there *any* packet from guest that reaches finance?" with a proof or a counterexample. Large operators run such checks before each change; your `matrix2nft.py` keeps rules simple enough that you could write one yourself, since each rule is a box in the space of (source, destination, port).

Attack simulation is the other direction: in an authorised test, a tester starts from a stolen laptop and tries to reach the crown jewels. Segmentation that slowed a real tester *and* showed up in your drop logs is worth far more than a diagram.

**Think it through:** all 90 flows are correct, and a finance laptop is infected by email. What did segmentation do, and what did it not? *(It bounds where the laptop can go next; it does nothing for the data already inside finance. You still need patching, detection, backups, and people who report strange emails — segmentation is one layer, not the wall.)*

## Check yourself

1. With 8 zones and 4 ports, how many flows do you test?
2. The proof passes in the lab but production differs. Name two reasons.
3. Why does the prover run a listener on every port in every zone before testing?
4. A run reports `90 flows tested: 0 open, 90 blocked`. Why is that a red flag, not a triumph?
5. You plant an extra `v20→v50 accept` rule and rerun only `testonly.sh`. Why can you skip the rebuild?

**Answers.**
1. 8 × 7 × 4 = 224 ordered flows.
2. Rules added by hand in production that are not in the matrix; and paths the lab lacks — a second router, a dual-homed host, or Wi-Fi — that exist in production.
3. So "blocked" means the firewall blocked it, not that nothing was listening. Without a listener, every closed port looks "blocked" and 84 false passes hide a hole.
4. The flows that must be *open* are also failing — the network (or the listeners) is simply down, so "all blocked" proves nothing about the firewall. A correct run shows 6 open, 84 blocked.
5. The zones, listeners and firewall are already built and running; `testonly.sh` only re-probes, so it reflects the live ruleset including your inserted rule — rebuilding would just cost time.

## Your variation

Write a drift tool that reads the *live* ruleset with `nft -j list ruleset` and reports every rule that did not come from the matrix — catching exactly the hand-edited 2019 rule before an auditor does.

## Workplace note

"Ninety flows, tested nightly, zero deviations" is the kind of sentence that changes a meeting. Add a chart of deviations over time and you have a security metric that actually means something — and the evidence that turns "best practice" from a claim into a fact.
