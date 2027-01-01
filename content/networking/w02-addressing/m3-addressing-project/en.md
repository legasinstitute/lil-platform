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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** One plan for the whole company

This is the document every other network decision will rest on. KFL has a head office and data centre in Freetown, branches in Bo, Kenema and Makeni, and plans for two more sites within three years. We have `10.20.0.0/16`. Everything in it today was assigned by whoever was on duty.

Design the plan. Validate it with a script so it cannot rot. I will review it as if I were paying for it.

## Before you begin

This is the week-two capstone. It uses everything from m1 (addresses, masks, blocks) and m2 (VLSM, alignment, summarisation), plus a validator you will run on a real file. You need Python 3 and a text editor. No lab or root.

```console
$ mkdir -p ~/lil/net/w02-project && cd ~/lil/net/w02-project
$ python3 -c "import ipaddress, csv; print('tools ready')"
tools ready
```

The one idea to carry: **a good address plan is a structure, not a list.** When the site and the function can be read straight off an address, and when every site's subnets fall inside one aligned block, the plan summarises, filters and automates itself for years. When it is a list of whatever was free that day, every change is a risk. You are going to design the structure, write it as a file, and then make a machine enforce it — so that from now on a wrong plan cannot be merged.

## Concept

### Requirements — and challenging them

| Site | Staff devices | Warehouse devices | Phones | Servers | Guests | Notes |
|---|---|---|---|---|---|---|
| Freetown office | 420 | 0 | 180 | 0 | 150 | 6 floors |
| Freetown data centre | 0 | 0 | 0 | 300 | 0 | production, test and management kept apart |
| Bo | 200 | 100 | 50 | 10 | 40 | |
| Kenema | 90 | 260 | 30 | 10 | 20 | scanners double at harvest |
| Makeni | 60 | 40 | 20 | 5 | 20 | |
| Two future sites | unknown | unknown | unknown | unknown | unknown | assume the size of Bo |

Some of these numbers are not good enough to design with. Are staff devices counted today or at the peak? Do the 420 include phones already on Wi-Fi? "Scanners double at harvest" — is 260 the doubled figure or the starting one? Writing those questions down **is** part of the work. Where you cannot get an answer, state an assumption in the plan and size for it. A plan that hides its assumptions cannot be reviewed.

### Give the address a structure

Hierarchy makes a plan readable and summarisable. One pattern that works for a /16 with up to eight sites:

- Each **site** gets a `/19` — 32 consecutive `/24` blocks. Sites start at `10.20.0.0`, `10.20.32.0`, `10.20.64.0`, `10.20.96.0`, and so on.
- Within a site, the **block offset** always means the same **function**: offset 0 = management, 1 = staff, 2 = warehouse, 3 = voice, 4 = servers, 5 = guest. A function that needs more than one `/24` takes a contiguous, aligned run starting at its offset.

So `10.20.65.12` reads without a spreadsheet: third octet 65 sits in the `10.20.64.0/19` block (the third site), at offset `65 − 64 = 1`, which is **staff**. The site and the role are visible in the address itself.

This is one design, not the only answer. A `/19` per site is generous — a `/16` holds only eight of them:

| Prefix per site | Sites in a /16 | /24 blocks per site | Comment |
|---|---|---|---|
| /18 | 4 | 64 | huge sites, very few of them |
| /19 | 8 | 32 | generous; fine for ≤8 sites |
| /20 | 16 | 16 | branches; pair with a bigger block for HQ |
| /21 | 32 | 8 | tight; only if sites are small |

With Freetown office and data centre counted as two, plus Bo, Kenema, Makeni and two future sites, that is seven `/19`s of eight — one to spare. If that margin worries you, it should: work out the `/20`-for-branches alternative and choose deliberately.

### Functions become VLANs

Use the same VLAN number for the same function at every site — for example 10 staff, 20 warehouse, 30 voice, 40 servers, 50 guest, 99 management. You will build these switch-side in week 4; putting them in the plan now means the plan and the switches can never drift apart.

### Rules worth writing into the plan

| Rule | Why |
|---|---|
| The gateway is always the first usable address | anyone can guess it; tools can assume it |
| The first ten addresses are reserved (gateways, network gear); DHCP starts above | leaves room for static infrastructure |
| Router links and loopbacks come from their own block, never a site | they summarise and filter as one group |
| Guests never share a block with internal networks | one firewall rule covers all guests |
| Every subnet has an owner and a date | a plan with no owner becomes three plans |

### IPv6 beside it

Sites normally receive a `/48` from a provider or registry. Give each site a `/56` from it (256 networks), and put the VLAN number in the network part: VLAN 10 becomes `…:10::/64`. Host counts stop mattering — every `/64` is effectively unlimited. Use the documentation prefix `2001:db8::/32` for this project.

## Watch it done

Aminata never reviews a plan by eye first. She runs a validator that catches every arithmetic and overlap error, so the meeting can be spent on the questions only people can answer. Here is the validator running on a trainee's draft that has three planted faults:

Save this as `plan.csv`:

```text
site,name,vlan,subnet,gateway,hosts_now,hosts_3y
Freetown,mgmt,99,10.20.0.0/24,10.20.0.1,20,40
Freetown,staff,10,10.20.4.0/22,10.20.4.1,420,600
Freetown,voice,30,10.20.8.0/24,10.20.8.1,180,240
Freetown,guest,50,10.20.16.0/24,10.20.16.1,150,200
DC,servers,40,10.20.32.0/23,10.20.32.1,300,400
Bo,mgmt,99,10.20.64.0/24,10.20.64.1,20,40
Bo,staff,10,10.20.65.0/24,10.20.65.1,200,240
Bo,warehouse,20,10.20.66.0/24,10.20.66.1,100,130
Kenema,mgmt,99,10.20.96.0/24,10.20.96.1,20,40
Kenema,warehouse,20,10.20.97.0/24,10.20.97.1,260,520
Kenema,voice,30,10.20.97.128/26,10.20.97.129,30,40
Makeni,guest,50,10.20.128.0/24,10.20.128.1,20,20
```

```console
$ python3 plan_check.py plan.csv 10.20.0.0/16
```

"The machine finds the arithmetic," she says. "Kenema's warehouse is a `/24` but the harvest doubling needs 520 — that is a renumber waiting to happen. The voice subnet was carved out of the same `/24`, so they overlap. And someone gave Makeni's twenty guests a whole `/24`. None of those needs a meeting. What needs a meeting is *why Kenema has its own server VLAN* and *who decided guests get 150 at head office* — and those are the only things I will ask about."

## Lab

### Part A. Requirements and structure

1. **Requirements document.** For each site, list what you were told, what is missing, the question you would ask, and the assumption you are sizing for instead. Size for three years, counting devices not people.
2. **Compare two structures.** Work out at least two hierarchies — `/19` per site, and `/20` per branch with a larger block for Freetown. Compare them on sites possible, waste, and how readable an address is. Choose one and write the one sentence that justifies it.

### Part B. Write and validate the plan

3. **Write the plan** as `plan.csv` with columns `site,name,vlan,subnet,gateway,hosts_now,hosts_3y`. Cover every site, the data-centre split (production, test, management apart), guests, management, router links and loopbacks. Start from the sample above and correct its three faults.
4. **Type the validator** and run it. Read each line: it parses every subnet, checks it is inside the `/16`, checks the gateway is a real usable address, checks three-year capacity, warns on gross over-sizing, detects overlaps, catches a VLAN used twice at one site, and prints the summary route each site can advertise.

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
        try:
            net = ipa.ip_network(r["subnet"])
        except ValueError as e:
            bad.append(f"{where}: {e}"); continue
        gw, need = ipa.ip_address(r["gateway"]), int(r["hosts_3y"])
        usable = net.num_addresses - (2 if net.prefixlen < 31 else 0)
        if not net.subnet_of(block):
            bad.append(f"{where}: {net} is outside {block}")
        if gw not in net or (gw in (net[0], net[-1]) and net.prefixlen < 31):
            bad.append(f"{where}: gateway {gw} is not a usable address in {net}")
        if usable < need:
            bad.append(f"{where}: {usable} usable addresses, {need} needed in three years")
        elif need > 2 and usable > 8 * need:
            warn.append(f"{where}: {net} is more than eight times the need ({need})")
        for other, w in nets:
            if net.overlaps(other):
                bad.append(f"{where}: {net} overlaps {other} ({w})")
        nets.append((net, where))
    seen = {}
    for i, r in enumerate(rows, 2):
        k = (r["site"], r["vlan"])
        if k in seen:
            bad.append(f"line {i}: VLAN {r['vlan']} is used twice at {r['site']}")
        seen[k] = i
    flagged = {b.split(": ")[0] for b in bad}
    for site in sorted({r["site"] for r in rows}):
        mine = [ipa.ip_network(r["subnet"]) for i, r in enumerate(rows, 2)
                if r["site"] == site and f"line {i} ({site}/{r['name']})" not in flagged]
        if mine:
            print(f"{site:12} can be advertised as {', '.join(map(str, ipa.collapse_addresses(mine)))}")
    return bad, warn

if __name__ == "__main__":
    bad, warn = audit(list(csv.DictReader(open(sys.argv[1]))), sys.argv[2])
    for b in bad: print("FAIL", b)
    for w in warn: print("WARN", w)
    print("Plan accepted" if not bad else f"{len(bad)} problem(s) to fix")
    sys.exit(1 if bad else 0)
```

Run it on the sample and read every line:

```console
$ python3 plan_check.py plan.csv 10.20.0.0/16
Bo           can be advertised as 10.20.64.0/23, 10.20.66.0/24
DC           can be advertised as 10.20.32.0/23
Freetown     can be advertised as 10.20.0.0/24, 10.20.4.0/22, 10.20.8.0/24, 10.20.16.0/24
Kenema       can be advertised as 10.20.96.0/24
Makeni       can be advertised as 10.20.128.0/24
FAIL line 11 (Kenema/warehouse): 254 usable addresses, 520 needed in three years
FAIL line 12 (Kenema/voice): 10.20.97.128/26 overlaps 10.20.97.0/24 (line 11 (Kenema/warehouse))
WARN line 13 (Makeni/guest): 10.20.128.0/24 is more than eight times the need (20)
2 problem(s) to fix
```

5. **Fix the faults.** Resize Kenema warehouse for 520, move the voice subnet out of the overlap, and right-size the Makeni guest network. Re-run until the script prints `Plan accepted`. **Try it yourself:** before you fix the overlap, change Kenema voice to `10.20.98.0/26` and predict whether the overlap clears *and* whether warehouse still fails — then run it and check both.
6. **Add a check of your own.** Read the audit function and add one rule, such as "the gateway must be the *first* usable address" or "every function uses the same VLAN at every site". Prove it fires on a plan that breaks it.

### Part C. Automate, extend, defend

7. **Make the check automatic.** Put `plan.csv` and `plan_check.py` in a Git repository with a GitHub Actions job that runs the validator on every pull request. From now on a wrong address plan literally cannot be merged.
8. **Add the IPv6 plan** as a second table with the same VLANs, each site a `/56` from `2001:db8::/32`.
9. **Migration.** Freetown today uses `192.168.1.0/24` for everything. Write the order in which you would move it, how both networks run side by side meanwhile, and how you would roll back if a step failed.
10. **Defend it.** Present to another learner who has read the requirements and will ask three hard questions, or record a five-minute walk-through.

## Common mistakes

- Designing for today's numbers exactly, with no growth.
- Choosing sizes site by site with no pattern, so nothing summarises and every route is its own line in every router.
- Forgetting the networks nobody asks for: management, cameras, door controllers, printers, router links.
- Putting a function's subnet at an unaligned offset so it cannot be summarised with the rest of the site.
- Making the plan a spreadsheet on one person's laptop. If it is not in version control with a validator, there will soon be three plans and one outage.

## Go deeper

A plan is also a **security design**. If all guest networks fall inside one summary, a single rule at each border isolates every guest in the company; if all management networks do too, one rule protects every switch. Look at your plan and ask which firewall rules it makes trivial and which it makes impossible — that is a design decision you are making now, whether or not you notice.

It is also an **automation design**. When subnet, VLAN and gateway can be computed from a site number and a function number, router configurations can be *generated* from the plan instead of typed. In week 7 you will generate a firewall from a table the same way. Teams that reach this point stop having address outages, because the plan and the devices are the same source of truth.

**Think it through:** a new manager wants each *department* to have its own subnet at every site, instead of each *function*. What do you say? *(Departments reorganise often and have the same technical access needs; subnets should follow security and technical boundaries, which are stable. Control by department belongs in identity and access systems, not in the address plan — otherwise every reorg becomes a renumber.)*

## Check yourself

1. How many `/19` blocks are in a `/16`, and how many does KFL's three-year plan consume?
2. Why keep router links and loopbacks in their own block rather than inside a site?
3. The validator prints `FAIL ... 254 usable addresses, 520 needed in three years`. What is the fix, and why is fixing it now cheaper than later?
4. Two subnets in the plan are `10.20.97.0/24` and `10.20.97.128/26`. Will the validator complain, and what exactly is wrong?
5. Why does the validator refuse to include a failed subnet in a site's "can be advertised" summary?

**Answers.**
1. Eight. With Freetown office and data centre separate, that is seven used and one spare — thin enough that you should reconsider sizes or move branches to `/20`.
2. They are never user networks, so a single rule can filter them and a single route can summarise them; and moving or renumbering a site never touches them.
3. Give the subnet a larger prefix (here a `/23`, 510 usable — still short of 520, so a `/22`). Fixing it on paper costs minutes; fixing it after deployment means renumbering live devices, changing DHCP, firewall rules and documentation, during a harvest.
4. Yes — they overlap. `10.20.97.128/26` (`.128`–`.191`) lies inside `10.20.97.0/24` (`.0`–`.255`), so two different networks claim the same addresses; the validator reports the overlap and the row that caused it.
5. Because a broken subnet's address is not trustworthy, so folding it into a summary would advertise a range the plan has not actually validated — better to show only the subnets that passed.

## Your variation

Write `render.py`: read `plan.csv` and print the interface configuration for one site's router — one stanza per VLAN, each with its subnet and gateway address. That turns the plan into device configuration automatically, and you will reuse it in week 5 when you configure routing.

## Workplace note

This is a real deliverable, called an IP address management (IPAM) plan. In an interview, bring it. Very few junior candidates can show a hierarchical plan with a validator and a pipeline that refuses to merge a broken version — and that single artefact says more about how you will work than any answer you could give out loud.
