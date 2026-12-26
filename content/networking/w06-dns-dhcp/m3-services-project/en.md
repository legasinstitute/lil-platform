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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Services that survive a bad night

Your office server works. Now all sites need it. If the Freetown server fails at 2 a.m., Bo's morning shift must still log in at 6. And I do not want anyone editing configuration files by hand on servers, because that is how the duplicate addresses started.

## Concept

### Requirements

- Two DNS and DHCP servers, in Freetown and Bo, on the routed network from week 5.
- Every site's machines get an address, router, DNS servers and domain.
- Internal names resolve everywhere. External names are forwarded to an outside resolver.
- The loss of either server causes no loss of service for users.
- All configuration comes from one file in version control.

### Availability is arithmetic and honesty

If one server is available 99 percent of the time, it is down for about 3.7 days a year. Two **independent** servers, either of which is enough, are both down only 0.01 percent of the time, about 53 minutes. The important word is *independent*. Two servers on the same power supply, or updated by the same script in the same minute, fail together.

### Two ways to share DHCP

| | Split range | Shared leases |
|---|---|---|
| How | server A gives .100 to .149, B gives .150 to .199 | both know all leases |
| For | nothing to synchronise, simple, works with dnsmasq | full range always, a machine keeps its address |
| Against | each half must be big enough alone | more complex; needs Kea or similar |

Start with split ranges. Choose the complex one only when you can name the problem it solves.

### One source of truth

Your week 2 `plan.csv` already lists sites, subnets and gateways. Add a file of reservations, and *generate* both servers' configuration from them. A generated file carries a header that says "do not edit" and which version it came from. A change is then a pull request, a review, an automatic check, and a deployment that is the same every time.

### Deploying without fear

1. Generate. 2. Check the syntax (`dnsmasq --test`). 3. Deploy to **one** server. 4. Test real answers there. 5. Only then the second. If step 4 fails, half of the service is untouched. This is called a rolling deployment.

## Watch it done

Aminata's generator is short, because the thinking is in the data:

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

"It refuses to run if two hosts share an address. The mistake that caused last year's outage can no longer be written."

## Lab

**1. Design document first**: diagram of the sites and servers, what each client is told, the failure cases, and what users notice in each.

**2. Extend the plan and generator.** Add at least one safety check of your own, for example that a reserved address lies in a known subnet and outside every dynamic range.

**3. Build it** on top of `routed-lab.sh`: a server in Freetown and one in Bo, clients at all three sites, and a relay on each router (`dnsmasq --port=0 --dhcp-relay=ROUTER_ADDRESS,SERVER_ADDRESS`, one line for each server). Give clients both DNS servers.

**4. Test from the user's side.** Write `test_services.sh`. For each site: get an address, check router and DNS servers, resolve an internal name, an alias and a reverse lookup, and check that an unknown internal name is *not* sent outside.

**5. Fail each server** and run the tests again. Measure how long a lookup takes when the *first* DNS server in the list is dead. Users will feel this. Find the client settings that shorten it (`options timeout:1 attempts:2` in `resolv.conf`) and measure again.

**6. Practise a bad deployment.** Put a wrong address in the plan that passes the syntax check. Follow the five deployment steps and show at which step it was caught and how you went back.

**7. Write the runbook** for someone who has never seen this system, awake at 2 a.m.: symptoms, first three commands, how to tell which server is ill, how to restart safely, how to go back to the previous version, and whom to call.

**8. Exchange runbooks** with another learner. Break something in each other's lab. Follow only what is written. Correct the runbook where you had to guess.

## Common mistakes

- Testing failure by stopping the *second* server only.
- Forwarding internal names outside. It leaks the names of your machines, and gives wrong answers when someone registers a similar domain.
- Monitoring that the process runs, and not that it answers correctly.
- A runbook that begins with three pages of theory.

## Go deeper

An idea from large operators: **anycast**. Many servers announce the *same* address, and routing takes each user to the nearest living one. If a server fails, it stops announcing, and users move within the time that routing needs, with no client time-out at all. You already have the pieces: give both servers 10.20.254.53/32 on a loopback interface and announce it in OSPF. Public resolvers such as 1.1.1.1 and the root servers work this way.

**Think it through:** with anycast, a server whose DNS program has crashed but whose routing still runs is worse than a dead one. Why, and what do you add? (It keeps attracting users and answers nobody. A health check must withdraw the route when a real lookup fails.)

## Check yourself

1. Two servers are each available 99.5 percent of the time and are independent. How much is both down in a year?
2. Why is deployment to one server at a time not enough on its own?

**Answers.** 1: 0.005 x 0.005 = 0.0025 percent, about 13 minutes. 2: without a test of real answers between the two, you deploy the same fault twice.

## Your variation

Implement the anycast design above in your lab with a health check, and compare the interruption with your two-address design.

## Workplace note

This project shows the whole cycle: requirement, design, automation, test, failure, runbook. Present it in that order. Employers rarely see a junior engineer who has practised the failure as well as the feature.
