# file: cidr.py
"""A subnet calculator written from the bits up. Usage: python3 cidr.py 10.20.5.130/26"""
import sys

def to_int(a):
    parts = [int(x) for x in a.split(".")]
    if len(parts) != 4 or not all(0 <= p <= 255 for p in parts): raise ValueError(f"bad address {a}")
    return parts[0] << 24 | parts[1] << 16 | parts[2] << 8 | parts[3]

def to_text(n): return ".".join(str(n >> s & 255) for s in (24, 16, 8, 0))

def subnet(cidr):
    addr, bits = cidr.split("/"); bits = int(bits); n = to_int(addr)
    mask = (0xFFFFFFFF << (32 - bits)) & 0xFFFFFFFF     # `bits` ones, then zeros
    net, last = n & mask, n | (~mask & 0xFFFFFFFF)      # AND keeps the network, OR fills the host part
    usable = last - net + 1 if bits >= 31 else last - net - 1
    return dict(address=n, mask=mask, network=net, broadcast=last, usable=usable, bits=bits)

if __name__ == "__main__":
    s = subnet(sys.argv[1])
    for k in ("address", "mask", "network", "broadcast"):
        b = f"{s[k]:032b}"; b = ".".join(b[i:i+8] for i in (0, 8, 16, 24))
        print(f"{k:10} {to_text(s[k]):16} {b}")
    lo, hi = (s["network"], s["broadcast"]) if s["bits"] >= 31 else (s["network"] + 1, s["broadcast"] - 1)
    print(f"{'hosts':10} {to_text(lo)} to {to_text(hi)}  ({s['usable']} usable)")
