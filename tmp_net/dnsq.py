# file: dnsq.py
"""Ask a DNS question by hand. Usage: python3 dnsq.py NAME SERVER [A|AAAA|MX|TXT|NS]"""
import random, socket, struct, sys
TYPES = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "MX": 15, "TXT": 16, "AAAA": 28}; NAMES = {v: k for k, v in TYPES.items()}
CODES = {0: "NOERROR", 2: "SERVFAIL", 3: "NXDOMAIN", 5: "REFUSED"}

def question(name, qtype):
    qid = random.randrange(65536)
    head = struct.pack("!6H", qid, 0x0100, 1, 0, 0, 0)          # flags 0x0100: please recurse for me
    labels = b"".join(bytes([len(p)]) + p.encode() for p in name.rstrip(".").split(".")) + b"\0"
    return qid, head + labels + struct.pack("!2H", TYPES[qtype], 1)

def read_name(msg, i):
    out, end = [], None
    while msg[i]:
        if msg[i] >= 0xC0:                                      # a pointer to a name seen earlier
            end = end or i + 2; i = (msg[i] & 0x3F) << 8 | msg[i + 1]; continue
        out.append(msg[i + 1:i + 1 + msg[i]].decode()); i += 1 + msg[i]
    return ".".join(out) + ".", end or i + 1

def ask(name, server, qtype="A"):
    qid, msg = question(name, qtype)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(3); s.sendto(msg, (server, 53)); ans, _ = s.recvfrom(4096)
    rid, flags, qd, an, ns, ar = struct.unpack("!6H", ans[:12]); assert rid == qid, "answer to someone else's question"
    print(f"{len(msg)} bytes asked, {len(ans)} received, {CODES.get(flags & 15, flags & 15)}, authoritative={bool(flags & 0x0400)}, truncated={bool(flags & 0x0200)}")
    _, i = read_name(ans, 12); i += 4
    for _ in range(an):
        owner, i = read_name(ans, i); t, _, ttl, n = struct.unpack("!2HIH", ans[i:i + 10]); i += 10; d = ans[i:i + n]
        text = {1: lambda: ".".join(map(str, d)), 28: lambda: socket.inet_ntop(socket.AF_INET6, d), 16: lambda: d[1:].decode(),
                15: lambda: f"{struct.unpack('!H', d[:2])[0]} {read_name(ans, i + 2)[0]}"}.get(t, lambda: read_name(ans, i)[0])()
        print(f"{owner:28} {ttl:6} {NAMES.get(t, t):5} {text}"); i += n

if __name__ == "__main__": ask(*sys.argv[1:])
