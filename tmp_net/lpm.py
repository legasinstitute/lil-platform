# file: lpm.py
"""How a router chooses. Usage: python3 lpm.py 10.20.2.77"""
import ipaddress as ipa, sys
TABLE = [("0.0.0.0/0", "ISP", 0), ("10.20.0.0/16", "core", 110), ("10.20.2.0/24", "warehouse", 110),
         ("10.20.2.64/26", "scanner VLAN", 1), ("10.20.2.0/24", "backup link", 200)]

def lookup(dst):
    dst = ipa.ip_address(dst); hits = [(ipa.ip_network(n), hop, pref) for n, hop, pref in TABLE if dst in ipa.ip_network(n)]
    return sorted(hits, key=lambda h: (-h[0].prefixlen, h[2]))      # longest prefix first, then most trusted source

if __name__ == "__main__":
    for i, (net, hop, pref) in enumerate(lookup(sys.argv[1])):
        print(f"{'USE  ' if i == 0 else 'match'} {str(net):16} via {hop:13} preference {pref}")
