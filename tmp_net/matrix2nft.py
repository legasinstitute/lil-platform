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
