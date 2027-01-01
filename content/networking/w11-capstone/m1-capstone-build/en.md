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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** All of it

You have built every part. Now build the *network*: three sites and a cloud portal — segmented, routed, named, protected, reachable from home and watched. On a clean machine, one command must create it and one command must prove it.

This is what KFL pays engineers for. Plan ten to fifteen hours over two weeks.

## Before you begin

This capstone integrates every earlier week, so gather those lab scripts and the `lab.sh` library in one folder. You need root and all the tools the course used (nftables, frr, dnsmasq-base, wireguard-tools, haproxy, iproute2).

```console
$ mkdir -p ~/lil/net/capstone && cd ~/lil/net/capstone
$ ls lab.sh plan_check.py matrix2nft.py ospf-lab.sh >/dev/null 2>&1 && echo "bring your earlier scripts here" || true
```

The one idea to hold: **integrate early, one step at a time, and keep the whole test green before moving on.** Every part already works alone; the capstone's difficulty is where they meet — does the firewall pass OSPF (its own IP protocol, not a port)? can a DHCP relay cross default-deny? does the VPN's MTU survive the path to the portal? Build in order (sites and routing → services → firewall in log-only → enforce → edge → VPN → monitoring), run the full acceptance test after each step, and commit each time. "Done" is not "works on my machine"; done is a stranger with a clean Ubuntu box and your README getting a green test in fifteen minutes.

## Concept

### Requirements

**Must have**

| # | Requirement |
|---|---|
| 1 | Address plan for all sites that passes `plan_check.py` |
| 2 | Three sites with VLANs (staff, warehouse, guest, servers, management); a trunked two-switch site |
| 3 | Dynamic routing between sites, with a measured repair after a link failure |
| 4 | DNS and DHCP at every site, surviving the loss of one server |
| 5 | Default-deny segmentation generated from an access matrix |
| 6 | A DMZ or cloud network with a load-balanced portal, public on 443 only |
| 7 | VPN for one remote user, limited by role, with proven removal |
| 8 | Monitoring with baselines and ≥5 alarms, each with a runbook step |
| 9 | One command to build, one to test, one to remove |

**Should have:** IPv6 on at least one path; configuration generated from the plan; tests in GitHub Actions. **Could have:** BGP to a simulated provider; anycast DNS; live-rules-vs-matrix comparison.

### Integration is the difficult part

Each part works alone; together, new questions appear — does the firewall let OSPF through (protocol 89, not a port)? can DHCP relays cross default-deny? does the VPN MTU survive the path to the portal? which source address do the monitoring probes use? Expect most of your time here, as in real projects — so integrate early and one step at a time.

### Definition of done

"It works on my machine" is not done. Done means a stranger with a clean Ubuntu machine and your README has a green test within fifteen minutes.

## Watch it done

Aminata shows the rhythm, not the solution — her commit history for a similar build:

```text
a1f  addresses: plan passes the check, 34 subnets
b27  sites: three routers, VLANs, matrix.sh 9/9
c90  ospf: static routes removed, repair 4.0 s (n=10, worst 4.3)
d13  services: two servers, relays; tests 21/21
e58  firewall: log only; found 4 forgotten flows (time sync, relay x2, monitoring)
f02  firewall: enforce; 1 regression: OSPF blocked, fixed
```

"Look at `e58`," she says. "Log-only mode found four flows I had forgotten, after twenty years. Had I enforced at once, I would have broken the network and blamed the firewall."

## Lab

### Part A. Plan and build in steps

1. **Plan** (one hour): a diagram, the integration order, a risk list naming the three things most likely to go wrong, and your weekly time budget.
2. **Build in steps** (sites+routing → services → firewall log-only → enforce → edge → VPN → monitoring), committing after each green test. **Try it yourself:** run the firewall in log-only mode first and write down every flow it logs as dropped that you did *not* expect — those are the ones that would have caused the outage.

### Part B. Accept it

3. Your network is judged by one program that knows your design only through two files, so it works for any structure.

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

Write `hosts.csv` and a `policy.csv` of **at least forty** lines, a third or more `shut`:

```text
from,to,proto,port,want,why
bo-staff,portal,tcp,443,open,Staff use the portal
bo-guest,ftn-files,tcp,445,shut,Guests reach nothing internal
internet,portal,tcp,22,shut,No administration from outside
```

### Part C. Prove, probe, document

4. **Failure tests**, scripted and measured: a link, a router, a DNS server, a portal server, and the VPN peer removed — each with expectation, result and recovery time.
5. **Performance:** measure throughput between two sites with `iperf3`, with and without the VPN and firewall, and explain the differences.
6. **Security test:** from guest, warehouse and DMZ try to reach everything (`nmap`, your own lab only) and compare with `blast.py` — any surprise is a finding.
7. **Documentation:** a README with a quick start, a design document with reasons, the address plan, the access matrix, a runbook, and known limits.
8. **Clean-machine test:** have someone follow the README without your help, or run it on a fresh VM or GitHub runner, and fix every place they had to stop.

## Common mistakes

- Building everything and testing at the end.
- Making the test pass by weakening it — your git history shows it.
- Hidden dependencies on your laptop: a package, a file in `/tmp`, a leftover namespace.
- Spending a week on the "could have" list while a "must have" is red.

## Go deeper

Large network teams now work exactly this way in production: **a source of truth** (address/inventory database), **generated configuration**, **automatic verification** before deployment, and **continuous comparison** of intent with reality — *intent-based networking*. Your capstone is a small, honest version: `policy.csv` is the intent and `accept.sh` checks reality.

The open question is completeness: a test checks the flows you thought of, while verification tools prove properties for all packets under a model that may itself omit a device bug. Good teams use both.

**Think it through:** which part of your network would you least like to explain at 3 a.m.? *(That is the part to simplify before the defence — complexity you cannot explain calmly is complexity you will mis-operate under pressure.)*

## Check yourself

1. Your firewall is default-deny and OSPF neighbours vanish. Which rule is missing, and in which chain?
2. Why run the firewall in log-only mode before enforcing?
3. `accept.sh` refuses to pass with "fewer than a third of the tests prove that something is blocked". Why is that check in the acceptance test at all?
4. Your build works when you run the scripts in order by hand but fails on a clean machine. Name two likely hidden dependencies.
5. You integrated everything at once and the network is down. What does the staged order (sites → services → firewall → …) buy you that the big-bang did not?

**Answers.**
1. Accept IP protocol `ospf` (protocol 89) between the routers, in the `input` chain (OSPF is addressed to the routers themselves, not forwarded) — and for the reply direction it is stateless multicast, so both neighbours need it.
2. To discover the flows you forgot (time sync, DHCP relay, monitoring) *without* an outage; enforcing first breaks them and hides the cause as "the firewall".
3. Because "everything is reachable" also passes a test that only checks what must be *open*; requiring blocked-flow tests forces you to prove the segmentation, not just connectivity — the half of the requirement that matters in an audit.
4. A package you installed earlier and forgot (not in the README/setup), and a leftover file or namespace in `/tmp` or `kfl-*` that your script assumes exists. Both vanish on a clean machine.
5. A known-good point to return to: after each green step you know the fault is in the step you just added, so you localise it in minutes instead of searching the whole network.

## Your variation

Replace one component with an alternative (BGP for OSPF, Kea for dnsmasq, IPsec for WireGuard) behind the *same* `accept.sh`, and write down what changed and what did not — proof that the acceptance test, not the implementation, is the contract.

## Workplace note

This repository is your strongest evidence as a network engineer. Put the diagram, the acceptance result and the recovery times at the top of the README — a recruiter gives it thirty seconds, and an engineer who is impressed will read for an hour.
