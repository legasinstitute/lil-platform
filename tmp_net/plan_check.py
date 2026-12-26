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
