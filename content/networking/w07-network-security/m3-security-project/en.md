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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Prove it

Last year a consultant told us that the network was "segmented in line with best practice". Nobody tested it. In March we found that the warehouse could reach finance on every port, because of one rule from 2019.

I do not want an assurance. I want evidence, for every pair of zones, that a machine can repeat every night.

## Concept

### The size of "every"

Six zones give 30 ordered pairs. Three interesting ports on each give 90 flows. Your matrix allows 6. So 84 tests must show *blocked*, and those are the important ones. No person will do that by hand each week, and no person needs to.

### Three ways a firewall test can lie

1. **Nothing was listening.** "Blocked" is meaningless if the target has no service on that port. The lab therefore runs a listener on *every* tested port in *every* zone.
2. **The test ran from the wrong place.** Tests must start inside each zone.
3. **The tester is wrong.** So test the tester: open a hole on purpose and see whether it is reported.

The third is the habit of a mature engineer. A test that has never failed has not yet proved that it can.

### Change, properly

A new flow follows a fixed path: request with a reason, line in the matrix, review, generation, automatic test in the lab, deployment, automatic test in production, record. If the lab proves every flow in under a minute, there is no excuse to skip it.

## Watch it done

```text
$ bash prove.sh
90 flows tested: 6 open, 84 blocked, 0 not as designed
```

Then Aminata plants a hole and runs only the test part again:

```text
$ sudo ip netns exec kfl-fw nft insert rule inet seg forward iifname v20 oifname v50 accept
90 flows tested: 9 open, 81 blocked, 3 not as designed
FAIL warehouse finance 22 is open
FAIL warehouse finance 443 is open
FAIL warehouse finance 5432 is open
```

"There is our 2019 rule, found in seconds. *Now* I believe the first result."

## Lab

**1. Prove the starting design.** Put `lab.sh`, `matrix2nft.py`, `zones.csv` and `matrix.csv` in one folder with this:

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

Split it into `build` and `test` parts, so that you can test without rebuilding.

**2. Test the tester.** Plant three different faults: an extra accept rule, a missing rule, and a rule with the wrong mask (for example `/16` in place of `/24`). Show that each is reported. If one is not, improve the test.

**3. Load your full matrix** from the last lesson. Extend the test to UDP (DNS), and explain why "blocked" is harder to prove for UDP. (Silence may mean blocked or simply no answer. Use a service that replies.)

**4. Add the internet edge**: join this design with the DMZ and address translation of the first lesson, so that one rule set covers inside, DMZ and outside. Add those tests.

**5. Protect the firewall itself.** Only the management zone may reach its SSH port. Limit ping. Log drops with a rate limit. Test all of it.

**6. Run the change process.** Logistics asks: "Scanners need to print labels on the new printer in the staff zone, today." Take it from request to proof. Decide whether the request is right as written: should the printer be in the staff zone at all?

**7. Automate.** Run the proof in GitHub Actions for every change to the matrix. An Ubuntu runner allows `sudo` and namespaces.

**8. Write the security report**: scope, method, results with date and version, exceptions with owners and end dates, what was **not** tested, and the three greatest remaining risks.

## Common mistakes

- Celebrating "all blocked" when the network was simply down. Always include flows that must be open.
- Testing with ping only. Your rules are about ports.
- Fixing a failed test by editing the firewall by hand. Fix the matrix and generate again.
- A report without a "not tested" section. Readers will assume that you tested it.

## Go deeper

Testing shows what happens for the packets you tried. **Formal analysis** can show what happens for *all* packets. Tools such as Batfish read router and firewall configurations, build a mathematical model, and answer questions such as "is there any packet from guest that reaches finance?" with a proof or a counterexample. Large operators run such checks before each change. Your `matrix2nft.py` keeps the rules simple enough that you could write such a check yourself: each rule is a box in the space of source, destination and port.

Attack simulation is the other direction. In an authorised test, a tester starts from a stolen laptop and tries to reach the crown jewels. Segmentation that slowed a real tester, and *detected* them through your drop logs, is worth far more than a diagram.

**Think it through:** all 90 flows are correct. A finance laptop is infected through email. What did segmentation do for you, and what did it not? (It limits where the laptop can go. It does nothing for data inside finance. You need patching, detection, backups and people who report strange emails.)

## Check yourself

1. With 8 zones and 4 ports, how many flows do you test?
2. The proof passes in the lab but production differs. Name two reasons.

**Answers.** 1: 8 x 7 x 4 = 224. 2: rules added by hand in production; other paths, such as a second router or Wi-Fi, that the lab does not have.

## Your variation

Write a comparison tool that reads the *live* rule set with `nft -j list ruleset` and reports every rule that did not come from the matrix.

## Workplace note

"Ninety flows, tested nightly, zero deviations" is the kind of sentence that changes a meeting. Add a chart of deviations over time, and you have a security metric that means something.
