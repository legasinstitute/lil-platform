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
