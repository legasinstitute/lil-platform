---
id: m3-addressing-project
lang: en
title: "Project: a complete addressing scheme for KFL"
minutes: 240
outcomes:
  - "Gather and challenge requirements for a whole organisation."
  - "Design a hierarchical IPv4 plan with room for growth, and a matching IPv6 plan."
  - "Validate the plan automatically and keep it under version control."
  - "Defend design decisions to a reviewer."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** One plan for the whole company

This is the document every other network decision will rest on. KFL has a head office and data centre in Freetown, branches in Bo, Kenema and Makeni, and plans for two more sites within three years. We have 10.20.0.0/16. Everything in it today was assigned by whoever was on duty.

Design the plan. I will review it as if I were paying for it.

## Concept

### Requirements

| Site | Staff devices | Warehouse devices | Phones | Servers | Guests | Notes |
|---|---|---|---|---|---|---|
| Freetown office | 420 | 0 | 180 | 0 | 150 | 6 floors |
| Freetown data centre | 0 | 0 | 0 | 300 | 0 | production, test and management kept apart |
| Bo | 200 | 100 | 50 | 10 | 40 | |
| Kenema | 90 | 260 | 30 | 10 | 20 | scanners double at harvest |
| Makeni | 60 | 40 | 20 | 5 | 20 | |
| Two future sites | unknown | unknown | unknown | unknown | unknown | assume the size of Bo |

Every site also needs a management network for its switches, routers and cameras, and links between routers.

Some of these numbers are not good enough to design with. Are staff devices counted today or at the peak? Do the 420 include phones on Wi-Fi? What is "double at harvest": 260 already doubled, or 520? Writing the questions down is part of the work. Where you cannot get an answer, state an assumption and size for it.

### Give the address a structure

Hierarchy makes a plan readable and summarisable. One pattern that works:

```text
10.20.SSSS SFFF.HHHHHHHH      S = site (0-31)   F = function (0-7)   H = host
```

Each site gets a /19, 32 blocks of 256 addresses, numbered in order. Within a site the same function always sits in the same place: 0 management, 1 staff, 2 warehouse, 3 voice, 4 servers, 5 guest. Then 10.20.65.12 is readable without a spreadsheet: site block 64 (the third site), offset 1 (staff). This is one design, not the only answer. A /19 for Makeni is generous and gives you only eight blocks in the /16. Whether that is right depends on how many sites KFL will ever have. Work out the alternatives and choose.

### Functions become VLANs

Use the same VLAN number for the same function at every site, for example 10 staff, 20 warehouse, 30 voice, 40 servers, 50 guest, 99 management. You will build these in week 4.

### Rules worth writing into the plan

- The gateway is always the first usable address.
- The first ten addresses of each subnet are fixed (gateway, spare gateway, network devices). DHCP starts above them.
- Links between routers and router loopback addresses come from their own block, not from any site.
- Guest networks never share a block with internal ones, so one firewall rule covers them all.
- Every subnet has an owner and a date.

### IPv6 beside it

Sites normally receive a /48 from their provider or a regional registry. Give each site a /56 from it, which holds 256 networks, and put the VLAN number in the last digits of the network part: VLAN 10 becomes `...:10::/64`. The number of hosts no longer matters. Use the documentation prefix `2001:db8::/32` in this project.

## Watch it done

Aminata reviews a trainee's first plan with a script, before reading a word of it:

```text
$ python3 plan_check.py plan.csv 10.20.0.0/16
Bo           can be advertised as 10.20.64.0/23, 10.20.66.0/24
FAIL line 5 (Kenema/warehouse): 254 usable addresses, 520 needed in three years
FAIL line 7 (Kenema/voice): 10.20.99.0/26 overlaps 10.20.96.0/22 (line 5 (Kenema/warehouse))
WARN line 9 (Makeni/guest): 10.20.133.0/24 is more than eight times the need (20)
2 problem(s) to fix
```

"The machine finds the arithmetic. That leaves the meeting for the questions only people can answer: why does Kenema need its own server network, and who decided guests get 150?"

## Lab

**1. Requirements document.** List what you were told, what is missing, the question you would ask and the assumption you made instead. Size for three years ahead.

**2. Compare two structures.** Work out at least two hierarchies, for example /19 for each site, or /20 for branches with a /18 for Freetown. Compare them for number of sites possible, waste, and how readable an address is. Choose one and say why.

**3. Write the plan** as `plan.csv` with the columns `site,name,vlan,subnet,gateway,hosts_now,hosts_3y`. Cover all sites, the data centre split, guests, management, router links and loopbacks.

**4. Validate it.**

Save this as `plan_check.py`:

```python
# file: plan_check.py
"""Audit an address plan. CSV columns: site,name,vlan,subnet,gateway,hosts_now,hosts_3y
Usage: python3 plan_check.py plan.csv 10.20.0.0/16"""
import csv, ipaddress as ipa, sys

def audit(rows, block):
    block = ipa.ip_network(block); bad, warn, nets = [], [], []
    for i, r in enumerate(rows, 2):
        where = f"line {i} ({r['site']}/{r['name']})"
        try: net = ipa.ip_network(r["subnet"])
        except ValueError as e: bad.append(f"{where}: {e}"); continue
        gw, need = ipa.ip_address(r["gateway"]), int(r["hosts_3y"])
        usable = net.num_addresses - (2 if net.prefixlen < 31 else 0)
        if not net.subnet_of(block): bad.append(f"{where}: {net} is outside {block}")
        if gw not in net or gw in (net[0], net[-1]) and net.prefixlen < 31: bad.append(f"{where}: gateway {gw} is not a usable address in {net}")
        if usable < need: bad.append(f"{where}: {usable} usable addresses, {need} needed in three years")
        elif need > 2 and usable > 8 * need: warn.append(f"{where}: {net} is more than eight times the need ({need})")
        for other, w in nets:
            if net.overlaps(other): bad.append(f"{where}: {net} overlaps {other} ({w})")
        nets.append((net, where))
    seen = {}
    for i, r in enumerate(rows, 2):
        k = (r["site"], r["vlan"])
        if k in seen: bad.append(f"line {i}: VLAN {r['vlan']} is used twice at {r['site']}")
        seen[k] = i
    for site in sorted({r["site"] for r in rows}):
        mine = [ipa.ip_network(r["subnet"]) for r in rows if r["site"] == site and not any(f"/{r['name']})" in b for b in bad)]
        if mine: print(f"{site:12} can be advertised as {', '.join(map(str, ipa.collapse_addresses(mine)))}")
    return bad, warn

if __name__ == "__main__":
    bad, warn = audit(list(csv.DictReader(open(sys.argv[1]))), sys.argv[2])
    for b in bad: print("FAIL", b)
    for w in warn: print("WARN", w)
    print("Plan accepted" if not bad else f"{len(bad)} problem(s) to fix"); sys.exit(bool(bad))
```

Read the audit function and add at least one check of your own, such as "the gateway is the first usable address" or "each function uses the same VLAN everywhere".

**5. Make the check automatic.** Put the plan and the script in a Git repository with a GitHub Actions job that runs the check on every pull request. From now on a wrong address plan cannot be merged.

**6. Add the IPv6 plan** as a second table with the same VLANs.

**7. Migration.** Freetown today uses 192.168.1.0/24 for everything. Write the order in which you would move it, how both networks run side by side meanwhile, and how you would go back if a step failed.

**8. Defend it.** Record a five-minute walk-through, or present to another learner who has read the requirements and will ask three hard questions.

## Common mistakes

- Designing for today's numbers exactly.
- Choosing sizes site by site with no pattern, so nothing can be summarised.
- Forgetting the networks nobody asks for: management, cameras, door controllers, printers, router links.
- Making the plan a spreadsheet on one person's laptop. If it is not in version control, there will soon be three plans.

## Go deeper

A plan is also a **security design**. If all guest networks fall inside one summary, a single rule at each border isolates them. If management networks do too, one rule protects every switch in the company. Look at your plan and ask which firewall rules it makes simple and which it makes impossible.

It is also an **automation design**. When subnet, VLAN and gateway can be calculated from a site number and a function number, router configurations can be generated from the plan. In week 7 you will generate a firewall from a table in the same way. Teams that reach this point stop having address outages.

**Think it through:** a new manager wants each *department* to have its own subnet at every site instead of each *function*. What do you say? (Departments reorganise often and have the same access needs. Subnets should follow security and technical needs. Control by department belongs in identity systems.)

## Check yourself

1. How many /19 blocks are in a /16, and how many of them does KFL's three-year plan use?
2. Why keep router links in their own block?

**Answers.** 1: eight; with Freetown office and data centre separate that is seven, which leaves only one. If that worries you, it should: reconsider the sizes. 2: they are never user networks, so they can be filtered and summarised as a group, and moving a site does not touch them.

## Your variation

Write `render.py`, which reads the plan and prints the interface configuration for one site's router: one block per VLAN with its gateway address. You will use it in week 5.

## Workplace note

This is a real deliverable, called an IP address management plan. In an interview, bring it. Few junior candidates can show a validated plan with a pipeline that protects it.
