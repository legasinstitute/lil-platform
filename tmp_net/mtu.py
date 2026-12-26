# file: mtu.py
"""What is left for data inside a tunnel? Usage: python3 mtu.py [outer MTU]"""
import sys
LAYERS = {"plain Ethernet": 0, "GRE over IPv4": 20 + 4, "IP-in-IP": 20, "VXLAN over IPv4": 20 + 8 + 8 + 14,
          "WireGuard over IPv4": 20 + 8 + 32, "WireGuard over IPv6": 40 + 8 + 32, "WireGuard over IPv4, PPPoE line": 20 + 8 + 32 + 8}
mtu = int((sys.argv + ["1500"])[1])
print(f"{'tunnel':32} {'overhead':>8} {'inner MTU':>9} {'TCP MSS':>8} {'efficiency':>10}")
for name, o in LAYERS.items():
    inner = mtu - o; mss = inner - 40                                  # 20 bytes IPv4 + 20 bytes TCP
    print(f"{name:32} {o:8} {inner:9} {mss:8} {mss / (mtu + 38):10.1%}")   # 38: Ethernet header, checksum, preamble, gap
