# file: peel.py
"""Peel a captured frame one layer at a time. Usage: python3 peel.py [hex]"""
import struct, sys

FRAME = ("02 00 00 00 00 02 02 00 00 00 00 01 08 00"            # Ethernet: to, from, type
         "45 00 00 3a 1c 46 40 00 40 06 00 00 0a 14 01 0a 0a 14 02 14"   # IPv4
         "c3 50 00 50 00 00 03 e8 00 00 07 d0 50 18 01 f6 00 00 00 00"   # TCP
         "47 45 54 20 2f 20 48 54 54 50 2f 31 2e 31 0d 0a 0d 0a")        # HTTP

def mac(b): return ":".join(f"{x:02x}" for x in b)
def ip(b):  return ".".join(str(x) for x in b)

def peel(frame):
    to, frm, etype = frame[:6], frame[6:12], struct.unpack("!H", frame[12:14])[0]
    print(f"Ethernet  {len(frame):3} bytes  {mac(frm)} -> {mac(to)}  type 0x{etype:04x}")
    if etype != 0x0800: return print("          not IPv4, stopping")
    pkt = frame[14:]
    ihl = (pkt[0] & 15) * 4                       # header length is counted in 4-byte words
    total, ttl, proto = struct.unpack("!H", pkt[2:4])[0], pkt[8], pkt[9]
    print(f"IPv4      {total:3} bytes  {ip(pkt[12:16])} -> {ip(pkt[16:20])}  ttl {ttl}  protocol {proto}")
    if proto != 6: return print("          not TCP, stopping")
    seg = pkt[ihl:total]
    sport, dport, seq, ack = struct.unpack("!HHII", seg[:12])
    off, flags = (seg[12] >> 4) * 4, seg[13]
    names = [n for i, n in enumerate("FIN SYN RST PSH ACK URG".split()) if flags >> i & 1]
    print(f"TCP       {len(seg):3} bytes  port {sport} -> {dport}  seq {seq} ack {ack}  {'+'.join(names)}")
    data = seg[off:]
    print(f"Data      {len(data):3} bytes  {data!r}")
    print(f"\nOverhead: {len(frame) - len(data)} bytes of headers to carry {len(data)} bytes of data")

peel(bytes.fromhex(" ".join(sys.argv[1:]) or FRAME))
