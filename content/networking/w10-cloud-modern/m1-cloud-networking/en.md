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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** The database that was on the internet

A partner company placed its customer database in the cloud. The security group said "allow 5432 from 0.0.0.0/0", because a developer needed access from home. It was found by a scanner within hours.

We will build our portal in the cloud next. You already know everything that is needed. The names are different, the mistakes are the same.

## Concept

### Translation table

| You built | In the cloud | Note |
|---|---|---|
| the whole lab | virtual private cloud (VPC, or VNet in Azure) | your own address space |
| a subnet with its VLAN | subnet | in AWS it lives in one availability zone; in Azure and Google Cloud it spans the region |
| routing table | route table | attached to subnets (in Google Cloud, to the network) |
| router's outside interface | internet gateway | does nothing without a route *and* a public address |
| masquerade | NAT gateway | lets private machines call out; you pay for each hour and each gigabyte |
| stateful firewall on the host | **security group** | allow rules only, follows the machine |
| stateless filter at the border | **network ACL** (AWS) | numbered allow and deny rules, must allow replies |
| routed link between sites | peering, transit gateway, VPN | peering does not pass traffic on to a third network |

"Public subnet" is only a phrase. It means a subnet whose route table sends 0.0.0.0/0 to an internet gateway.

### Security group or ACL?

The **security group** is stateful. Allow the request and the reply is automatic. Its best feature is that a rule can name *another group* instead of an address: "database accepts 5432 from members of `app`". Machines come and go and the rule stays right. The **ACL** is stateless. For each allowed request you must also allow the reply to a high port. Use groups for almost everything, and ACLs for a few broad statements such as "the data subnet never talks to the internet".

### The path of a packet

For a connection from A to B, all of these must agree: A's group outbound, the route from A's subnet, A's ACL outbound, B's ACL inbound, B's group inbound, B's ACL outbound for the reply, A's ACL inbound for the reply, and the route back. Eight gates. One closed gate gives silence. That is why cloud network faults feel mysterious to people who try things at random, and simple to people who walk the list.

### Design for failure of a building

Providers divide regions into **availability zones** with separate power and network. A design on two zones survives the loss of one. So each layer (public, application, data) has a subnet in at least two zones, and each zone has its own way out.

### Defaults that cost

- Traffic *out* of the cloud and *between* zones is billed. A chatty design can cost more in traffic than in machines.
- A NAT gateway charges for each gigabyte. Large transfers to the provider's own storage should use a private endpoint.
- Address ranges cannot easily be changed. Choose one that does not overlap with your offices (week 2).

## Watch it done

Aminata describes a three-layer design as data and lets a small analyser walk the gates:

```text
$ python3 vpc.py design.json
ok   41.223.0.9   -> lb1            443  open
ok   41.223.0.9   -> app1          8080  blocked: app-a has no path from the internet
ok   lb1          -> app1          8080  open
ok   app1         -> db1           5432  open
ok   lb1          -> db1           5432  blocked: security group of the sender, outbound
ok   app1         -> 151.101.1.1    443  open
ok   db1          -> 151.101.1.1    443  blocked: security group of the sender, outbound
```

"Four lines open, three blocked, and the program says *which gate* closed. Now the partner's mistake." She adds the famous rule, 5432 from 0.0.0.0/0, to the database group and tests from outside. "Still blocked. No path from the internet, no public address, and the ACL. Three more walls. One careless rule should never be enough to lose the data. That is **defence in depth**."

## Lab

**1. The analyser and the design.**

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

**2. Read `reach`** and write the eight gates in the order the code checks them. Compare with the list above.

**3. Repair four faults.** Make each change separately, predict the message, run, and undo: remove the outbound rule from the `data` ACL; change `private` to have no default route; remove "public" from lb1; swap the numbers so that a deny rule comes before the allow.

**4. Reproduce the partner's leak completely.** How many changes are needed before the database is truly reachable from the internet? List them. Each is a wall that someone removed.

**5. Add a second zone**: subnets `public-b`, `app-b`, `data-b`, machines in them, and tests. Show that the loss of zone A leaves a working path.

**6. Add a check for danger.** Write `lint_vpc.py`: fail if any group allows 0.0.0.0/0 on a port other than 80 or 443, if a data subnet has a default route, or if the design overlaps 10.20.0.0/16.

**7. Do it for real (optional).** If you have a cloud account with a **budget alarm set first**, build the smallest version with OpenTofu, test it, and destroy it the same day. NAT gateways and public addresses cost money while they exist. Never use a company account for practice.

## Common mistakes

- Opening a port "for a moment" to test. Use the provider's reachability tool, or your analyser.
- Rules by IP address for machines that are replaced automatically.
- Forgetting the reply rule in an ACL. The connection hangs, though the inbound rule is right.
- Assuming that peering is transitive. If A peers with B and B with C, A cannot reach C.
- Putting everything into one subnet because "the security group protects it".

## Go deeper

There is no switch inside a cloud network. When your machine sends a frame, software on the physical host looks up where the target virtual machine lives, wraps the packet (much like VXLAN), and sends it across a routed network. ARP requests are answered by that software, not broadcast. Your group rules are enforced on the host before the packet leaves. This is why sniffing a neighbour does not work and why broadcast and multicast are limited.

Because the whole configuration is data, it can be **proved**. AWS, Microsoft and others run automated reasoning over customers' network rules to answer "can anything on the internet reach this?" for *all* packets. Your analyser tests single cases. The professional tools treat ports and addresses as sets.

**Think it through:** finance asks why the network bill doubled. The number of machines did not change. What do you check? (Traffic between zones, data through NAT gateways, traffic to the internet, by flow logs and the billing report by usage type. A backup that crosses zones through NAT is a classic.)

## Check yourself

1. A machine has a public address and an open group but is unreachable. What is missing?
2. Which gate needs a rule for the reply, the group or the ACL?

**Answers.** 1: probably the route from its subnet to the internet gateway, or an ACL. 2: the ACL.

## Your variation

Teach `vpc.py` to read the JSON plan from `tofu show -json`, so that a real design is checked before anything is created.

## Workplace note

Most cloud leaks are configuration errors, not clever attacks. The engineer who adds a ten-line check to the pipeline prevents more incidents than the one who buys another product.
