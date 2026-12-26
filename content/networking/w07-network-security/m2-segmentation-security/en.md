---
id: m2-segmentation-security
lang: en
title: "Segmentation and least-privilege network design"
minutes: 180
outcomes:
  - "Group systems into zones by risk and need."
  - "Write an access matrix that business owners can approve."
  - "Generate firewall rules from the matrix."
  - "Assess a design by asking what an attacker could reach."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** What can a scanner reach?

A supplier's report says attackers entered another logistics company through a warehouse scanner, and reached the finance database in forty minutes. The board asks: could that happen to us?

I want an answer in one table, and I want the firewall to be *made from* that table, so they can never disagree.

## Concept

### Think like the attacker

Most serious incidents do not begin at the important system. They begin at a weak one, a phished laptop, an old camera, a forgotten server, and then move sideways. This is called **lateral movement**. Segmentation does not stop the first break-in. It decides how far the second step can go.

For any design ask: *if this machine is taken over, what can it reach?* That set is its **blast radius**. The aim is to make it small and known.

### Choosing zones

Group systems that have the same **exposure** (who can reach them), the same **sensitivity** (what harm if lost) and the same **need** to communicate. For KFL:

| Zone | Contains | Why separate |
|---|---|---|
| guest | visitors | not trusted at all |
| staff | laptops | exposed to email and web |
| warehouse | scanners, sensors | old software, rarely updated |
| servers | order system | many need it, few may manage it |
| finance | payment systems | highest value |
| mgmt | administration of all devices | whoever owns this owns everything |

Too few zones, and everything is reachable. Too many, and nobody understands the rules, so someone adds "any". Six to ten clear zones suit most medium organisations.

### The access matrix

One line for each allowed flow: from, to, protocol, port, **reason** and **owner**. Everything not listed is denied. Business owners can read it, and that is the point: they know whether the warehouse truly needs the database.

Rules for writing it:

- Name the *service*, not "any".
- If you cannot name the reason, the flow is not approved.
- Direction is who **starts** the connection.
- Management flows start in the management zone only.
- Give temporary access an end date.

### Policy, rules and tests from one source

In most companies three things describe the policy: a document, the firewall and somebody's memory. They drift apart within months. If the matrix is data, a program can produce both the rules *and* the tests. Then a disagreement becomes impossible or is found the same day.

## Watch it done

Aminata's matrix has six lines. The program refuses a careless seventh:

```text
$ python3 matrix2nft.py zones.csv matrix.csv
line 8: every rule needs a reason and an owner
line 8: 'any port' is not least privilege
```

With that line removed, it writes the rules:

```text
iifname "v20" ip saddr 10.20.20.0/24 oifname "v40" ip daddr 10.20.40.0/24 tcp dport 443
  counter accept comment "warehouse-servers: Scanners post deliveries"
```

She answers the board: "A stolen scanner can reach the order system on port 443, and nothing else. Not the database, not finance, not staff. The remaining risk is a weakness *in the order system itself*. So that is where the next money should go."

## Lab

**1. Zones and matrix.** Save the starting files.

Save this as `zones.csv`:

```text
zone,interface,subnet
staff,v10,10.20.10.0/24
warehouse,v20,10.20.20.0/24
guest,v30,10.20.30.0/24
servers,v40,10.20.40.0/24
finance,v50,10.20.50.0/24
mgmt,v99,10.20.99.0/24
```

Save this as `matrix.csv`:

```text
from,to,proto,port,reason,owner
staff,servers,tcp,443,Staff use the order system,Applications
warehouse,servers,tcp,443,Scanners post deliveries,Logistics
finance,servers,tcp,443,Finance use the order system,Applications
finance,servers,tcp,5432,Finance reporting reads the database,Finance
mgmt,servers,tcp,22,Administration,Infrastructure
mgmt,finance,tcp,22,Administration,Infrastructure
```

**2. The generator.**

Save this as `matrix2nft.py`:

```python
# file: matrix2nft.py
"""Turn an access matrix into a firewall and a test list, so the policy, the rules and the tests cannot drift apart.
CSV columns: from,to,proto,port,reason,owner      Usage: python3 matrix2nft.py zones.csv matrix.csv > kfl.nft"""
import csv, sys
zones = {r["zone"]: r for r in csv.DictReader(open(sys.argv[1]))}          # zone,interface,subnet
rules = list(csv.DictReader(open(sys.argv[2]))); errors = []
for i, r in enumerate(rules, 2):
    for side in ("from", "to"):
        if r[side] not in zones: errors.append(f"line {i}: unknown zone {r[side]}")
    if not r["reason"].strip() or not r["owner"].strip(): errors.append(f"line {i}: every rule needs a reason and an owner")
    if r["proto"] not in ("tcp", "udp"): errors.append(f"line {i}: protocol must be tcp or udp")
    if r["port"] in ("", "any", "*"): errors.append(f"line {i}: 'any port' is not least privilege")
if errors: sys.exit("\n".join(errors))
print("flush ruleset\ntable inet seg {\n  chain forward {\n    type filter hook forward priority filter; policy drop;")
print("    ct state vmap { established : accept, related : accept, invalid : drop }")
for r in rules:
    a, b = zones[r["from"]], zones[r["to"]]
    print(f'    iifname "{a["interface"]}" ip saddr {a["subnet"]} oifname "{b["interface"]}" ip daddr {b["subnet"]} '
          f'{r["proto"]} dport {r["port"]} counter accept comment "{r["from"]}-{r["to"]}: {r["reason"][:60]}"')
print('    limit rate 10/minute log prefix "seg-drop "\n    counter comment "default deny"\n  }\n}')
```

Run it, read the output beside the matrix, and check the syntax with `nft -c -f`.

**3. Challenge the matrix.** Two of its lines deserve an argument. Finance reads the order database directly on 5432: what is the risk, and what would you propose? (A read-only copy or a reporting interface.) Management reaches finance by SSH: from which machines, used by whom, with which second factor?

**4. Complete it for KFL.** Add what is missing: DNS and DHCP for all zones, printing, time synchronisation, updates, backups, monitoring, guest internet. Every line needs a reason and an owner. You will find that the forgotten flows are the infrastructure ones.

**5. Calculate the blast radius.** Write `blast.py`: read the matrix and print, for each zone, what an attacker could reach **directly** and what in **further steps**, assuming that every reached service might be taken over:

```python
# file: blast.py
"""How far could an attacker walk? Usage: python3 blast.py zones.csv matrix.csv"""
import csv, sys
zones = [r["zone"] for r in csv.DictReader(open(sys.argv[1]))]
flows = {z: {} for z in zones}
for r in csv.DictReader(open(sys.argv[2])): flows[r["from"]].setdefault(r["to"], []).append(r["port"])
for start in zones:
    seen, frontier, steps = {start}, {start}, []
    while frontier:
        nxt = {t for z in frontier for t in flows[z]} - seen
        if nxt: steps.append(", ".join(f"{t}({'/'.join(sorted({p for z in frontier for p in flows[z].get(t, [])}))})" for t in sorted(nxt)))
        seen |= nxt; frontier = nxt
    print(f"{start:10} " + ("  then  ".join(steps) or "nothing"))
```

Which zone has the largest radius? What does that say about protecting it?

**6. Find the shortcut.** Real segmentation fails at machines with a foot in two zones: a server with two network cards, a laptop on cable and guest Wi-Fi, a vendor's remote-access box. List three that could exist at KFL and how you would discover each.

**7. Write the board's page**: the question, the answer, the table, the remaining risk and the next step, with no technical words that you do not explain.

## Common mistakes

- Zones by department. Two departments with the same laptops and the same needs are one zone.
- One huge "servers" zone. A test server and the payroll server do not belong together.
- Allowing replies as a separate rule. State handles them. A reverse rule *opens* the other direction.
- Exempting administrators from everything. Their laptops are the best target in the company.

## Go deeper

**Micro-segmentation** takes this to each machine: the filter sits on every host or virtual switch, so two servers in the same subnet cannot talk unless allowed. Cloud security groups and Kubernetes network policies are the same idea. The difficulty is never the technology. It is knowing the real flows. So start by *observing*: log what is used for a month, propose a matrix, run it in "log only" mode, and enforce last.

**Industrial and medical networks** use the zone and conduit model of the ISA/IEC 62443 standards. Devices there may be twenty years old and cannot be patched, and a scan can stop a machine. Separation is often their only protection.

**Think it through:** marketing asks for a rule: "allow the new cloud tool, all ports, all addresses, urgent". What do you answer? (Ask what it does and who starts the connection. It is almost always HTTPS *from* staff to named hosts, which may already work. If it is urgent, give the smallest rule that works, with an end date and an owner.)

## Check yourself

1. The warehouse sends data to the server and gets answers. How many matrix lines are needed?
2. Finance can be reached by one zone only. Is it safe?

**Answers.** 1: one. 2: only as safe as that zone, the management zone, and as every machine in finance that reads email.

## Your variation

Add an `expires` column. The generator should leave out expired rules and warn about those ending within 14 days.

## Workplace note

An access matrix with owners is one of the most requested documents in audits against ISO 27001 and PCI DSS. Being the person who can produce it from live, tested data is a career advantage in both security and network teams.
