---
id: m3-services-project
lang: en
title: "Project: core network services for KFL"
minutes: 270
outcomes:
  - "Design name and address services for several sites with no single point of failure."
  - "Automate configuration from one source of truth."
  - "Test services from the user's side, including failure."
  - "Write the runbook that others will use at night."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Services that survive a bad night

Your office server works. Now all sites need it. If the Freetown server fails at 2 a.m., Bo's morning shift must still log in at 6. And I do not want anyone editing configuration files by hand on servers — that is how the duplicate addresses started. Generate everything from the plan, test it from the user's side, and write the runbook the on-call person will actually follow.

## Before you begin

This is the week-six capstone. It builds on `plan.csv` from week 2, the `lab.sh` library, and `routed-lab.sh` from week 5. You need root and `dnsmasq-base`.

```console
$ mkdir -p ~/lil/net/w06-project && cd ~/lil/net/w06-project
$ ls lab.sh routed-lab.sh plan.csv >/dev/null 2>&1 && echo "prereqs present" || echo "bring lab.sh, routed-lab.sh, plan.csv here"
```

The one idea to hold: **configuration is generated from one source of truth, never typed on a server.** Your week-2 `plan.csv` already says who owns which subnet and gateway; a short generator turns it into both servers' dnsmasq configuration, refusing to emit a duplicate address. A change then becomes a reviewed pull request and an identical deployment, not a late-night edit that nobody else can reproduce. The second idea, inseparable from the first: **test from the user's side and practise the failure**, because a service that works until 2 a.m. and then cannot be recovered by the person on call is not really working.

## Concept

### Requirements

- Two DNS+DHCP servers, in Freetown and Bo, on the routed network from week 5.
- Every site's machines get an address, router, DNS servers and domain.
- Internal names resolve everywhere; external names are forwarded to an outside resolver.
- Loss of *either* server causes no loss of service.
- All configuration comes from one file in version control.

### Availability is arithmetic — and honesty about independence

| Design | Yearly downtime (per server 99%) |
|---|---|
| one server | ~3.7 days |
| two independent servers, either sufficient | ~53 minutes |
| two servers sharing power or one deploy script | they fail together — back to ~3.7 days |

The load-bearing word is **independent**. Two servers on the same power feed, or updated by the same script in the same minute, are one server wearing two names.

### Two ways to share DHCP

| | Split range | Shared leases |
|---|---|---|
| How | A gives `.100–.149`, B gives `.150–.199` | both know all leases |
| For | nothing to synchronise; simple; works with dnsmasq | full range always; a machine keeps its address |
| Against | each half must be big enough alone | more complex; needs Kea or similar |

Start with split ranges. Choose the complex option only when you can name the problem it solves.

### One source of truth, and deploying without fear

Your `plan.csv` lists sites, subnets and gateways; add a file of reservations and *generate* both servers' configuration. A generated file carries a "do not edit" header and the version it came from, so a change is a pull request, a review, an automatic check, and an identical deployment. Roll it out safely:

| Step | Action | If it fails here |
|---|---|---|
| 1 | generate the config from the plan | fix the plan, not the server |
| 2 | check syntax (`dnsmasq --test`) | caught before any server sees it |
| 3 | deploy to **one** server | the other is untouched |
| 4 | test *real answers* on that server | roll back; half the service never changed |
| 5 | only now deploy the second | both verified, not both broken |

## Watch it done

Aminata's generator is short, because the thinking lives in the data:

```python
# file: render_services.py
"""Generate dnsmasq configuration for one server from the address plan.
Usage: python3 render_services.py plan.csv hosts.txt A|B > server.conf
hosts.txt lines: name mac address"""
import csv, ipaddress as ipa, sys
plan, hosts, half = sys.argv[1], sys.argv[2], sys.argv[3]
print("# GENERATED from the address plan. Do not edit: change the plan and run render_services.py\n"
      "domain-needed\nbogus-priv\nno-resolv\nno-hosts\nserver=9.9.9.9\nserver=1.1.1.1\nlocal=/kfl.example/\ndhcp-authoritative")
seen = set()
for r in csv.DictReader(open(plan)):
    if r["name"] not in ("staff", "warehouse", "voice", "guest"): continue
    net = ipa.ip_network(r["subnet"]); tag = f'{r["site"]}-{r["name"]}'.lower().replace(" ", "")
    first, last = int(net[0]) + 11, int(net[-1]) - 1                 # the first ten addresses are fixed devices
    middle = (first + last) // 2; lo, hi = (first, middle) if half == "A" else (middle + 1, last)
    lease = "1h" if r["name"] == "guest" else "8h"
    print(f"dhcp-range=set:{tag},{ipa.ip_address(lo)},{ipa.ip_address(hi)},{net.netmask},{lease}")
    print(f"dhcp-option=tag:{tag},option:router,{r['gateway']}")
    print(f"dhcp-option=tag:{tag},option:domain-name,{r['site'].lower().replace(' ', '')}.kfl.example")
for line in open(hosts):
    name, mac, ip = line.split()
    if mac in seen or ip in seen: sys.exit(f"duplicate in {hosts}: {line.strip()}")
    seen |= {mac, ip}; print(f"dhcp-host={mac},{ip},{name},infinite\nhost-record={name}.kfl.example,{ip}")
```

"It refuses to run if two hosts share an address," she says. "The mistake that caused last year's outage can no longer be *written*." Server A gets the low half of every range, B the high half — either alone serves the whole office.

## Lab

### Part A. Generate from the plan

1. **Design document first:** a diagram of sites and servers, what each client is told, the failure cases, and what a user notices in each.
2. Type the generator and run it on your `plan.csv` plus a small `hosts.txt`:

```console
$ printf '%s\n' "files 02:00:00:00:00:f1 10.20.10.5" "printer 02:00:00:00:00:f2 10.20.10.6" > hosts.txt
$ python3 render_services.py plan.csv hosts.txt A > A.conf && dnsmasq --test --conf-file=A.conf
dnsmasq: syntax check OK.
```

3. **Prove it refuses a duplicate.** Add a clashing host and confirm the generator stops rather than emit a broken config:

```console
$ echo "again 02:00:00:00:00:f3 10.20.10.6" >> hosts.txt
$ python3 render_services.py plan.csv hosts.txt A > /dev/null && echo FAIL || echo "duplicate refused"
duplicate refused
```

**Try it yourself:** add a safety check of your own to the generator — for example, that a reserved address lies inside a known subnet and *outside* every dynamic range — and prove it fires on a plan that breaks it.

### Part B. Build two servers and test from the user's side

4. **Build it** on `routed-lab.sh`: a server in Freetown and one in Bo, clients at all three sites, a DHCP relay on each router (`dnsmasq --port=0 --dhcp-relay=ROUTER,SERVER`, one line per server), and both DNS servers handed to clients.
5. **Test from the user's side.** Write `test_services.sh`: for each site, get an address, check router and DNS servers, resolve an internal name, an alias and a reverse lookup, and confirm an *unknown* internal name is not forwarded outside.

### Part C. Fail it, deploy badly, write the runbook

6. **Fail each server** and re-run the tests. Measure how long a lookup takes when the *first* DNS server in the list is dead; shorten it with `options timeout:1 attempts:2` in `resolv.conf` and measure again — users feel exactly this difference.
7. **Practise a bad deployment.** Put a wrong address in the plan that still passes the syntax check, follow the five deployment steps, and show at which step it was caught and how you rolled back.
8. **Write the runbook** for someone who has never seen this system, awake at 2 a.m.: symptoms, first three commands, how to tell which server is ill, how to restart safely, how to revert, and whom to call. Then **exchange runbooks** with another learner, break each other's lab, follow only what is written, and fix the runbook wherever you had to guess.

## Common mistakes

- Testing failure by stopping the *second* server only — you never learn what losing the primary does.
- Forwarding internal names outside: it leaks your machine names and returns wrong answers if someone registers a similar public domain.
- Monitoring that the process runs, not that it answers correctly.
- A runbook that opens with three pages of theory instead of the first command to type.

## Go deeper

A technique from large operators: **anycast.** Many servers announce the *same* address and routing sends each user to the nearest living one; a failed server stops announcing and users move within routing's reconvergence time, with no client timeout at all. You have the pieces: give both servers `10.20.254.53/32` on a loopback and announce it in OSPF. Public resolvers (1.1.1.1) and the DNS root servers work this way.

**Think it through:** with anycast, a server whose DNS program has crashed but whose routing still runs is *worse* than a dead one. Why, and what do you add? *(It keeps attracting users and answers none of them — a black hole that looks healthy to routing. Add a health check that withdraws the route the moment a real lookup fails, so routing carries users elsewhere.)*

## Check yourself

1. Two servers are each available 99.5% of the time and are independent. How long is *both* down in a year?
2. Why is deploying to one server at a time not enough on its own?
3. `render_services.py` gives server A `.100–.149` and server B `.150–.199` of a range. If B is down all morning, do new clients still get addresses, and from where?
4. A user's first DNS server is dead; lookups "work but feel slow". What setting governs the delay, and what is the fix?
5. The generator refuses to run, printing `duplicate in hosts.txt`. Is that a failure of the tool?

**Answers.**
1. 0.005 × 0.005 = 0.000025 ≈ 13 minutes a year — *if* the two are genuinely independent.
2. Without a real-answer test between the two deployments, you simply deploy the same fault to both servers one after the other; the staging only helps if step 4 actually checks answers.
3. Yes — server A still hands out its half (`.100–.149`). New clients get addresses from A; that is the point of split ranges, each half large enough alone.
4. The resolver timeout before trying the second server (several seconds by default). `options timeout:1 attempts:2` in `resolv.conf` shortens the failover the user feels.
5. No — it is the tool doing its job: refusing to generate a config that would hand two devices the same address. The outage it prevents is exactly last year's.

## Your variation

Implement the anycast design with a health check in your lab, and compare the interruption a user sees against your two-address design — the difference between "failover within a client timeout" and "failover within routing".

## Workplace note

This project shows the whole cycle — requirement, design, automation, test, failure, runbook — so present it in that order. Employers rarely meet a junior engineer who has practised the *failure* as carefully as the feature, and the runbook someone else could follow at 2 a.m. is the proof that you have.
