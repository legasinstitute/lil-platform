---
id: m1-cloud-networking
lang: en
title: "Cloud networking: VPCs, subnets and security groups"
minutes: 180
outcomes:
  - "Map each cloud network part to what you already built."
  - "Trace a packet through routes, network ACLs and security groups."
  - "Find reachability faults with an analyser before deployment."
  - "Avoid the costly and dangerous defaults."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** The database that was on the internet

A partner company placed its customer database in the cloud. The security group said "allow 5432 from 0.0.0.0/0", because a developer needed access from home. A scanner found it within hours.

We build our portal in the cloud next. You already know everything needed — the names are different, the mistakes are the same.

## Before you begin

You need only Python 3 — the whole lesson is a reachability analyser over a design written as data. No cloud account, no money spent.

```console
$ mkdir -p ~/lil/net/w10-cloud && cd ~/lil/net/w10-cloud
$ python3 -c "import ipaddress, json; print('ready')"
ready
```

The one idea to hold: **a cloud network is the lab you already built, with new names — and every connection passes eight gates, so one careless rule should never be enough to lose data.** A VPC is your lab, a subnet is a subnet, a security group is the stateful host firewall, a network ACL is the stateless border filter. A packet from A to B must pass A's group-out, A's route, A's ACL-out, B's ACL-in, B's group-in, and the matching gates for the reply — eight in all. Cloud faults feel mysterious to people who try things at random and simple to people who walk the list. You will build an analyser that walks it for you and names *which* gate closed, and you will reproduce the partner's leak to see that three more walls stood behind the one they removed — defence in depth, made concrete.

## Concept

### Translation table

| You built | In the cloud | Note |
|---|---|---|
| the whole lab | virtual private cloud (VPC / VNet) | your own address space |
| a subnet with its VLAN | subnet | AWS: one availability zone; Azure/GCP: spans the region |
| routing table | route table | attached to subnets (in GCP, to the network) |
| router's outside interface | internet gateway | useless without a route *and* a public address |
| masquerade | NAT gateway | outbound for private machines; billed per hour and per GB |
| stateful host firewall | **security group** | allow rules only; follows the machine |
| stateless border filter | **network ACL** (AWS) | numbered allow/deny; must allow replies |
| routed link between sites | peering / transit gateway / VPN | peering is not transitive |

"Public subnet" is only a phrase: a subnet whose route table sends `0.0.0.0/0` to an internet gateway.

### Security group or ACL?

| | Security group | Network ACL |
|---|---|---|
| State | stateful — reply is automatic | stateless — allow the reply to a high port yourself |
| Rules | allow only | numbered allow *and* deny |
| Can reference | another group ("db accepts 5432 from members of `app`") | addresses only |
| Use for | almost everything | a few broad statements ("data subnet never talks to the internet") |

A group rule that names a group, not an address, stays correct as machines come and go — the single most useful cloud-networking feature.

### The path of a packet — eight gates

For A→B, all must agree: A's group-out, the route from A's subnet, A's ACL-out, B's ACL-in, B's group-in, B's ACL-out for the reply, A's ACL-in for the reply, and the route back. One closed gate gives silence — which is why walking the list beats guessing.

### Design for the failure of a building

Providers split regions into **availability zones** with separate power and network. A design across two zones survives losing one, so each layer (public, app, data) has a subnet in at least two zones, each with its own way out.

### Defaults that cost

- Traffic *out* of the cloud and *between* zones is billed; a chatty design can cost more in traffic than in machines.
- A NAT gateway charges per GB — large transfers to the provider's own storage should use a private endpoint.
- Address ranges cannot easily change later — pick one that does not overlap your offices (week 2).

## Watch it done

Aminata writes a three-layer design as data and lets the analyser walk the gates:

```console
$ python3 vpc.py design.json
ok   41.223.0.9   -> lb1            443  open
ok   41.223.0.9   -> app1          8080  blocked: app-a has no path from the internet
ok   lb1          -> app1          8080  open
ok   app1         -> db1           5432  open
ok   lb1          -> db1           5432  blocked: security group of the sender, outbound
ok   app1         -> 151.101.1.1    443  open
ok   db1          -> 151.101.1.1    443  blocked: security group of the sender, outbound
```

"Four open, three blocked, and it says *which gate* closed. Now the partner's mistake." She adds `5432 from 0.0.0.0/0` to the database group and tests from outside. "Still blocked — no path from the internet, no public address, and the ACL. Three more walls. One careless rule should never be enough to lose the data. That is **defence in depth**."

## Lab

### Part A. The analyser and the design

1. Type the analyser. It follows a packet exactly as a provider does: route table, ACL out and in, security group, and the return path.

Save this as `vpc.py`:

```python
# file: vpc.py
"""Reachability analyser for a cloud network design. Usage: python3 vpc.py design.json
It follows a packet the way a cloud provider does: route table, network ACL out and in, security group, and the way back."""
import ipaddress as ipa, json, sys
D = json.load(open(sys.argv[1])); net = ipa.ip_network
inside = lambda ip, cidr: ipa.ip_address(ip) in net(cidr)

def subnet_of(ip): return next((n for n, s in D["subnets"].items() if inside(ip, s["cidr"])), None)
def route(sub, ip):
    hits = [(net(c), t) for c, t in D["route_tables"][D["subnets"][sub]["routes"]].items() if inside(ip, c)]
    return max(hits, key=lambda h: h[0].prefixlen)[1] if hits else None
def acl(sub, way, ip, port):                                      # stateless: lowest number wins, end of list denies
    for r in sorted(D["acls"][D["subnets"][sub]["acl"]][way], key=lambda r: r["n"]):
        if inside(ip, r["cidr"]) and r["ports"][0] <= port <= r["ports"][1]: return r["allow"]
    return False
def group(host, way, ip, port):                                   # stateful, allow rules only
    for g in D["hosts"][host]["groups"]:
        for r in D["groups"][g][way]:
            who = r["from"]; ok = inside(ip, who) if "/" in who else any(who in h["groups"] and h["ip"] == ip for h in D["hosts"].values())
            if ok and r["ports"][0] <= port <= r["ports"][1]: return True
    return False

def reach(src, dst, port, back=50000):
    a = D["hosts"][src]["ip"] if src in D["hosts"] else src; b = D["hosts"][dst]["ip"] if dst in D["hosts"] else dst
    sa, sb = subnet_of(a), subnet_of(b)
    if src in D["hosts"] and not group(src, "out", b, port): return "blocked: security group of the sender, outbound"
    if sa:
        way = route(sa, b)
        if way is None: return f"blocked: no route from {sa}"
        if way == "internet" and not D["hosts"].get(src, {}).get("public"): return "blocked: internet gateway needs a public address"
        if sa != sb and not acl(sa, "out", b, port): return f"blocked: ACL of {sa}, outbound"
    if sb:
        if not sa and route(sb, a) != "internet": return f"blocked: {sb} has no path from the internet"
        if not sa and not D["hosts"][dst].get("public"): return "blocked: no public address"
        if sa != sb and not acl(sb, "in", a, port): return f"blocked: ACL of {sb}, inbound"
        if not group(dst, "in", a, port): return "blocked: security group of the receiver"
        if sa != sb and not acl(sb, "out", a, back): return f"blocked: ACL of {sb} stops the reply (it is stateless)"
    if sa and sa != sb and not acl(sa, "in", b, back): return f"blocked: ACL of {sa} stops the reply (it is stateless)"
    return "open"

bad = 0
for t in D["tests"]:
    got = reach(t["from"], t["to"], t["port"]); ok = got.startswith(t["want"]); bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {t['from']:12} -> {t['to']:12} {t['port']:5}  {got}")
sys.exit(bool(bad))
```

Save this as `design.json`:

```json
{"subnets": {
   "public-a":  {"cidr": "10.30.0.0/24",  "routes": "public",  "acl": "open"},
   "app-a":     {"cidr": "10.30.10.0/24", "routes": "private", "acl": "open"},
   "data-a":    {"cidr": "10.30.20.0/24", "routes": "local",   "acl": "data"}},
 "route_tables": {
   "public":  {"10.30.0.0/16": "local", "0.0.0.0/0": "internet"},
   "private": {"10.30.0.0/16": "local", "0.0.0.0/0": "nat"},
   "local":   {"10.30.0.0/16": "local"}},
 "acls": {
   "open": {"in":  [{"n": 100, "cidr": "0.0.0.0/0", "ports": [0, 65535], "allow": true}],
            "out": [{"n": 100, "cidr": "0.0.0.0/0", "ports": [0, 65535], "allow": true}]},
   "data": {"in":  [{"n": 100, "cidr": "10.30.10.0/24", "ports": [5432, 5432], "allow": true}],
            "out": [{"n": 100, "cidr": "10.30.10.0/24", "ports": [1024, 65535], "allow": true}]}},
 "groups": {
   "lb":  {"in": [{"from": "0.0.0.0/0", "ports": [443, 443]}], "out": [{"from": "app", "ports": [8080, 8080]}]},
   "app": {"in": [{"from": "lb",  "ports": [8080, 8080]}],     "out": [{"from": "db", "ports": [5432, 5432]}, {"from": "0.0.0.0/0", "ports": [443, 443]}]},
   "db":  {"in": [{"from": "app", "ports": [5432, 5432]}],     "out": []}},
 "hosts": {
   "lb1":  {"ip": "10.30.0.10",  "groups": ["lb"], "public": true},
   "app1": {"ip": "10.30.10.10", "groups": ["app"]},
   "db1":  {"ip": "10.30.20.10", "groups": ["db"]}},
 "tests": [
   {"from": "41.223.0.9", "to": "lb1",  "port": 443,  "want": "open"},
   {"from": "41.223.0.9", "to": "app1", "port": 8080, "want": "blocked"},
   {"from": "lb1",        "to": "app1", "port": 8080, "want": "open"},
   {"from": "app1",       "to": "db1",  "port": 5432, "want": "open"},
   {"from": "lb1",        "to": "db1",  "port": 5432, "want": "blocked"},
   {"from": "app1",       "to": "151.101.1.1", "port": 443, "want": "open"},
   {"from": "db1",        "to": "151.101.1.1", "port": 443, "want": "blocked"}]}
```

2. **Read `reach`** and write the eight gates in the order the code checks them; compare with the list in Concept.

### Part B. Break it, leak it

3. **Repair four faults**, each separately — predict the message, run, undo: remove the `data` ACL's outbound rule; give `private` no default route; remove `"public": true` from lb1; put a deny before the allow in an ACL. **Try it yourself:** for the removed-reply-rule case, predict whether the symptom is "blocked outbound" or "connection hangs", then check the exact message `vpc.py` prints.
4. **Reproduce the partner's leak completely.** How many changes before the database is truly reachable from the internet? List them — each is a wall someone removed (the group rule is only the first).

### Part C. Resilience and a guard

5. **Add a second zone** (`public-b`, `app-b`, `data-b`, machines, tests) and show that losing zone A leaves a working path.
6. **Add a danger check.** Write `lint_vpc.py` that fails if any group allows `0.0.0.0/0` on a port other than 80/443, if a data subnet has a default route, or if the design overlaps `10.20.0.0/16`.
7. **Do it for real (optional).** With a cloud account and a **budget alarm set first**, build the smallest version with OpenTofu, test it, and destroy it the same day. Never practise on a company account.

## Common mistakes

- Opening a port "for a moment" to test — use the reachability tool or your analyser.
- Rules by IP for machines that are replaced automatically — name a group instead.
- Forgetting the ACL reply rule — the connection hangs though the inbound rule is right.
- Assuming peering is transitive — A↔B and B↔C does not give A↔C.
- One big subnet "because the security group protects it".

## Go deeper

There is no switch inside a cloud network. When a machine sends a frame, software on the physical host looks up where the target VM lives, wraps the packet (much like VXLAN), and sends it across a routed fabric; ARP is answered by that software, not broadcast, and your group rules are enforced on the host before the packet leaves. That is why sniffing a neighbour fails and why broadcast/multicast are limited.

Because the whole configuration is data, it can be **proved**: AWS, Microsoft and others run automated reasoning over customers' rules to answer "can anything on the internet reach this?" for *all* packets. Your analyser tests single cases; the professional tools treat ports and addresses as sets.

**Think it through:** finance asks why the network bill doubled though machine count did not. What do you check? *(Cross-zone traffic, data through NAT gateways, and egress to the internet, via flow logs and the billing report by usage type. A backup that crosses zones through a NAT gateway is a classic.)*

## Check yourself

1. A machine has a public address and an open group but is unreachable. What is most likely missing?
2. Which gate needs its own rule for the reply — the group or the ACL?
3. The partner added `5432 from 0.0.0.0/0` to the db group and it was *still* blocked in the lab. Name the three walls that held.
4. A group rule says `from app` rather than a CIDR. Why is that better when machines autoscale?
5. `vpc.py` prints `blocked: ACL of data-a stops the reply (it is stateless)` though the inbound rule is correct. What is the one-line fix and why?

**Answers.**
1. The route from its subnet to the internet gateway (a "public subnet" is one whose route table sends `0.0.0.0/0` there) — or an ACL blocking it. A public address without that route reaches nothing.
2. The ACL (stateless). The security group is stateful, so its reply is automatic; the ACL must allow the reply to the high port explicitly.
3. No route from the internet to the data subnet; no public address on the database; and the data ACL, which permits only the app subnet. The group rule was the fourth wall, and three stood behind it.
4. Autoscaled machines get new IPs constantly; a rule naming the `app` group stays correct as members come and go, while a CIDR/IP rule breaks or over-broadens every scale event.
5. Add an outbound allow for the reply port range (high ports) to the data ACL. ACLs are stateless, so the inbound request being allowed does not imply the outbound reply is — both directions need a rule.

## Your variation

Teach `vpc.py` to read the plan from `tofu show -json`, so a real design is checked *before* anything is created — turning the analyser into a pre-deploy gate like `plan_check.py` was for addressing.

## Workplace note

Most cloud leaks are configuration errors, not clever attacks. The engineer who adds a ten-line reachability check to the pipeline prevents more incidents than the one who buys another product — and "can the internet reach the database? proven no, every commit" is a sentence auditors love.
