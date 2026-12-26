---
id: m1-capstone-build
lang: en
title: "Capstone part 1: build KFL's complete network"
minutes: 600
outcomes:
  - "Integrate addressing, switching, routing, services, security, VPN and monitoring in one tested design."
  - "Work from requirements to an accepted, reproducible build."
  - "Prove the result with an acceptance test that others can run."
  - "Document it for operation by someone else."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** All of it

You have built every part. Now build the network: three sites and a cloud portal, segmented, routed, named, protected, reachable from home and watched. On a clean machine, one command must create it and one command must prove it.

This is what KFL pays engineers for. Plan ten to fifteen hours over two weeks.

## Concept

### Requirements

**Must have**

1. Address plan for all sites that passes `plan_check.py`.
2. Three sites with VLANs for staff, warehouse, guest, servers and management; two switches joined by a trunk in at least one site.
3. Dynamic routing between sites, with a measured repair after a link failure.
4. DNS and DHCP at every site, surviving the loss of one server.
5. Default-deny segmentation generated from an access matrix.
6. A DMZ or cloud network with a load-balanced portal, reachable by the public on 443 only.
7. VPN for one remote user, limited by role, with proven removal.
8. Monitoring with baselines and at least five alarms, each with a runbook step.
9. One command to build, one to test, one to remove.

**Should have**: IPv6 on at least one path, configuration generated from the plan, tests in GitHub Actions.

**Could have**: BGP to a simulated provider, anycast DNS, a comparison of the live rules with the matrix.

### Integration is the difficult part

Every part works alone. Together, new questions appear: does the firewall let OSPF through? (It is its own protocol, number 89, not a port.) Can DHCP relays pass the default deny? Does the VPN's MTU survive the path to the portal? Which source address do the monitoring probes use? Expect most of your time to go here, as in real projects.

So integrate **early and one step at a time**: sites and routing first, then services, then the firewall in log-only mode, then default deny, then the edge, then VPN, then monitoring. After each step the whole test must pass before you continue. Commit each time.

### Definition of done

"It works on my machine" is not done. Done means that a stranger with a clean Ubuntu machine and your README has a green test within fifteen minutes.

## Watch it done

Aminata shows the rhythm, not the solution. Her commit history for a similar build:

```text
a1f  addresses: plan passes the check, 34 subnets
b27  sites: three routers, VLANs, matrix.sh 9/9
c90  ospf: static routes removed, repair 4.0 s (n=10, worst 4.3)
d13  services: two servers, relays; tests 21/21
e58  firewall: log only; found 4 forgotten flows (time sync, relay x2, monitoring)
f02  firewall: enforce; 1 regression: OSPF blocked, fixed
...
```

"Look at `e58`," she says. "Log-only mode found four flows that I had forgotten, after twenty years. Had I enforced at once, I would have broken the network and blamed the firewall."

## Lab

**1. Plan** (one hour): diagram, order of integration, a risk list with the three things most likely to go wrong, and your weekly time.

**2. Build in steps** as described, committing after each green test.

**3. Accept it.** Your network is judged by this program. It knows your design only through two files, so it works for any structure.

Save this as `accept.sh`:

```bash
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
```

Write `hosts.csv` and a `policy.csv` with **at least forty** lines, at least a third of them `shut`. Example:

```text
from,to,proto,port,want,why
bo-staff,portal,tcp,443,open,Staff use the portal
bo-guest,ftn-files,tcp,445,shut,Guests reach nothing internal
internet,portal,tcp,22,shut,No administration from outside
```

**4. Failure tests**, scripted and measured: a link, a router, a DNS server, a portal server, and the VPN peer removed. For each: expectation, result, time to recover.

**5. Performance**: measure throughput between two sites with `iperf3`, with and without the VPN and the firewall. Explain the differences.

**6. Security test.** From guest, warehouse and DMZ, try to reach everything (`nmap` inside your own lab only). Compare with `blast.py`. Any surprise is a finding.

**7. Documentation**: README with quick start, design document with reasons, address plan, access matrix, runbook, known limits.

**8. Clean-machine test.** Ask someone else to follow the README without your help, or run it on a fresh virtual machine or GitHub runner. Fix every place where they had to stop.

## Common mistakes

- Building everything and testing at the end.
- Making the test pass by weakening it. Your git history shows it.
- Hidden dependencies on your laptop: a package, a file in `/tmp`, a leftover namespace.
- Spending a week on the "could have" list while a "must have" is red.

## Go deeper

Large network teams now work this way in production: **a source of truth** (address and inventory database), **generated configuration**, **automatic verification** before deployment and **continuous comparison** of intent with reality. The research term is *intent-based networking*: you state what must be true, and software keeps it true. Your capstone is a small, honest version: `policy.csv` is the intent and `accept.sh` checks reality.

The open research question is completeness. A test checks the flows you thought of. Verification tools prove properties for all packets under a model, but the model may omit a bug in the device. Good teams use both.

**Think it through:** which part of your network would you least like to explain at 3 a.m.? (That is the part to simplify before the defence.)

## Check yourself

1. Your firewall is default deny and OSPF neighbours vanish. Which rule is missing?
2. Why run in log-only mode before enforcing?

**Answers.** 1: accept IP protocol `ospf` between routers, to the routers themselves, so in `input`. 2: to find forgotten flows without an outage.

## Your variation

Replace one component by an alternative (BGP for OSPF, Kea for dnsmasq, IPsec for WireGuard) behind the same acceptance test, and write what changed.

## Workplace note

This repository is your strongest evidence as a network engineer. Put the diagram, the acceptance result and the recovery times at the top of the README. A recruiter gives it thirty seconds. An engineer who is impressed will read for an hour.
