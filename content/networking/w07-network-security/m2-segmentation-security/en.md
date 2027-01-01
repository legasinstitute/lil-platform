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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** What can a scanner reach?

A supplier's report says attackers entered another logistics company through a warehouse scanner and reached the finance database in forty minutes. The board asks: could that happen to us?

I want the answer in one table — and I want the firewall to be *made from* that table, so the policy and the rules can never disagree.

## Before you begin

You need Python 3 and `nftables` (for the syntax check). The generation and blast-radius work is pure Python and runs anywhere.

```console
$ mkdir -p ~/lil/net/w07-security && cd ~/lil/net/w07-security
$ command -v python3 nft >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **segmentation decides how far the *second* step goes.** It does not stop the first break-in — a phished laptop or an unpatched scanner will happen — but it decides whether the attacker can then walk to the finance database. The tool for reasoning about that is an **access matrix**: one approved line per allowed flow, everything else denied, and the firewall *generated from it* so a human-readable policy and the enforced rules are the same artifact. You will also compute each zone's **blast radius** — what a compromise there could reach directly and in further steps — which turns "are we safe?" into a number the board can act on.

## Concept

### Think like the attacker

Most serious incidents do not begin at the important system; they begin at a weak one — a phished laptop, an old camera, a forgotten server — and move sideways. That is **lateral movement**. For any machine, ask: *if this is taken over, what can it reach?* That set is its **blast radius**, and the aim is to make it small and known.

### Choosing zones

Group systems with the same **exposure** (who can reach them), **sensitivity** (harm if lost) and **need** to communicate:

| Zone | Contains | Why separate |
|---|---|---|
| guest | visitors | not trusted at all |
| staff | laptops | exposed to email and web |
| warehouse | scanners, sensors | old software, rarely patched |
| servers | order system | many need it, few may manage it |
| finance | payment systems | highest value |
| mgmt | administration of all devices | whoever owns this owns everything |

Too few zones and everything is reachable; too many and nobody understands the rules, so someone writes "any". Six to ten clear zones suit most medium organisations.

### The access matrix

One line per allowed flow: from, to, protocol, port, **reason** and **owner**. Everything unlisted is denied. Business owners can read it — that is the point. Rules for writing it:

| Rule | Why |
|---|---|
| name the *service*, never "any" | "any" is the absence of a decision |
| no reason → not approved | a flow nobody can justify is a flow nobody owns |
| direction = who *starts* the connection | state handles the replies |
| management flows start in mgmt only | otherwise mgmt is reachable from everywhere |
| temporary access carries an end date | access granted "for now" outlives its reason |

### Policy, rules and tests from one source

In most companies the policy lives in three places — a document, the firewall, and someone's memory — which drift apart within months. If the matrix is *data*, a program produces both the rules and the tests from it, so a disagreement becomes impossible or is caught the same day.

## Watch it done

Aminata's matrix has six lines; the generator refuses a careless seventh:

```console
$ python3 matrix2nft.py zones.csv matrix.csv
line 8: every rule needs a reason and an owner
line 8: 'any port' is not least privilege
```

With that line removed it writes rules whose comments carry the reason:

```text
iifname "v20" ip saddr 10.20.20.0/24 oifname "v40" ip daddr 10.20.40.0/24 tcp dport 443
  counter accept comment "warehouse-servers: Scanners post deliveries"
```

She answers the board: "A stolen scanner can reach the order system on 443 and nothing else — not the database, not finance, not staff. The remaining risk is a weakness *in the order system itself*, so that is where the next money goes."

## Lab

### Part A. Zones, matrix, generator

1. Save the starting data.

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

2. Type the generator. It validates every line (known zones, a reason, an owner, a real protocol, a named port) before emitting a default-deny ruleset.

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

```console
$ python3 matrix2nft.py zones.csv matrix.csv > kfl.nft && nft -c -f kfl.nft && echo "syntax OK"
syntax OK
```

3. **Prove it refuses "any".** Append a careless rule and watch the generator reject it rather than emit an open firewall:

```console
$ cp matrix.csv m2.csv; echo "staff,finance,tcp,any,," >> m2.csv
$ python3 matrix2nft.py zones.csv m2.csv || echo "(refused, as it should)"
line 8: every rule needs a reason and an owner
line 8: 'any port' is not least privilege
(refused, as it should)
```

### Part B. Compute the blast radius

4. Type the blast-radius tool. For each zone it walks the matrix outward, assuming any reached service might itself be taken over, and prints what is reachable at each step.

Save this as `blast.py`:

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

```console
$ python3 blast.py zones.csv matrix.csv
```

Read the `warehouse` line: it can reach `servers(443)` and, because nothing is allowed *out* of servers, stops there. **Try it yourself:** before running, predict which zone has the *largest* radius and why — then confirm, and say what that tells you about where to spend defensive effort.

### Part C. Challenge, complete, report

5. **Challenge the matrix.** Two lines deserve an argument. Finance reads the order database directly on 5432 — what is the risk, and what would you propose instead (a read-only replica, a reporting interface)? Management reaches finance by SSH — from which machines, by whom, with what second factor?
6. **Complete it for KFL.** Add the flows everyone forgets: DNS/DHCP for all zones, printing, time sync, updates, backups, monitoring, guest internet. Every line needs a reason and an owner — the forgotten flows are almost always the infrastructure ones.
7. **Find the shortcut.** Segmentation fails at machines with a foot in two zones: a server with two NICs, a laptop on cable *and* guest Wi-Fi, a vendor's remote-access box. List three that could exist at KFL and how you would discover each.
8. **Write the board's page:** the question, the answer, the table, the remaining risk and the next step — no technical word left unexplained.

## Common mistakes

- Zones by department. Two departments with the same laptops and needs are one zone.
- One huge "servers" zone — a test box and the payroll server do not belong together.
- Allowing replies as a separate rule. State handles them; a reverse rule *opens* the other direction.
- Exempting administrators from everything. Their laptops are the best target in the company.

## Go deeper

**Micro-segmentation** pushes the filter onto every host or virtual switch, so two servers in one subnet cannot talk unless allowed — cloud security groups and Kubernetes network policies are the same idea. The hard part is never the technology but knowing the real flows, so start by *observing*: log what is actually used for a month, propose a matrix, run it in log-only mode, and enforce last.

**Industrial and medical networks** use the zone-and-conduit model of ISA/IEC 62443. Their devices may be twenty years old, unpatchable, and stoppable by a mere scan — so separation is often their only protection, and the matrix is the design, not an add-on.

**Think it through:** marketing asks for "allow the new cloud tool, all ports, all addresses, urgent". What do you answer? *(Ask what it does and who starts the connection — it is almost always HTTPS *from* staff to named hosts, which may already be allowed. If it is truly urgent, give the smallest rule that works, with an end date and an owner, never "any".)*

## Check yourself

1. The warehouse sends data to the server and gets answers. How many matrix lines are needed?
2. Finance is reachable from one zone only. Is it safe?
3. The generator rejects `staff,finance,tcp,any,,`. Give the two distinct reasons it prints.
4. `blast.py` shows `warehouse  then  servers(443)` and nothing further. Why does the walk stop there?
5. A server has two network cards, one in `servers` and one in `mgmt`. Why does that quietly defeat the matrix?

**Answers.**
1. One — the reply direction is handled by connection state, so you list only the flow the warehouse *starts*.
2. Only as safe as that one zone (and mgmt, which can reach finance), and as every machine in finance that also reads email. "Reachable from one zone" is necessary, not sufficient.
3. The port is `any` ("'any port' is not least privilege"), and the reason and owner fields are empty ("every rule needs a reason and an owner").
4. Nothing is allowed *out* of `servers` in the matrix, so once the attacker reaches it there is no further approved flow to follow — the radius ends. That is the design working.
5. Traffic can pass *through* the machine between the two zones without crossing the firewall, so the matrix (enforced at the firewall) never sees it — a dual-homed host is a hole the rules cannot close.

## Your variation

Add an `expires` column. The generator should omit expired rules and warn about any ending within 14 days — turning "temporary access" from a promise into something the tool enforces.

## Workplace note

An access matrix with owners is one of the most-requested documents in ISO 27001 and PCI DSS audits. Being the person who can produce it from live, tested data — not a stale spreadsheet — is a real advantage in both security and network teams.
