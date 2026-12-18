"""Tiny pcapng writer and packet builders (stdlib only) for deterministic practice captures."""
import base64
import hashlib
import random
import struct


def _csum(data):
    if len(data) % 2:
        data += b"\0"
    s = sum(struct.unpack(f"!{len(data) // 2}H", data))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return ~s & 0xFFFF


def _ip(a):
    return bytes(int(x) for x in a.split("."))


def _mac(ip):
    return b"\x02\x00" + _ip(ip)


class Capture:
    def __init__(self, t0, gateway_mac_for=None):
        self.frames = []  # (ts_us, bytes)
        self.t = int(t0 * 1_000_000)
        self.ipid = 1

    def tick(self, us):
        self.t += int(us)

    def _l3(self, src, dst, proto, payload):
        hdr = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(payload), self.ipid & 0xFFFF, 0x4000, 64, proto, 0, _ip(src), _ip(dst))
        self.ipid += 1
        hdr = hdr[:10] + struct.pack("!H", _csum(hdr)) + hdr[12:]
        eth = _mac(dst) + _mac(src) + b"\x08\x00"
        self.frames.append((self.t, eth + hdr + payload))
        return len(self.frames)  # 1-based frame number

    def udp(self, src, sport, dst, dport, data):
        seg = struct.pack("!HHHH", sport, dport, 8 + len(data), 0) + data
        ph = _ip(src) + _ip(dst) + struct.pack("!BBH", 0, 17, len(seg))
        c = _csum(ph + seg) or 0xFFFF
        return self._l3(src, dst, 17, seg[:6] + struct.pack("!H", c) + seg[8:])

    def tcp(self, src, sport, dst, dport, seq, ack, flags, data=b""):
        f = sum({"F": 1, "S": 2, "R": 4, "P": 8, "A": 16}[x] for x in flags)
        seg = struct.pack("!HHIIBBHHH", sport, dport, seq & 0xFFFFFFFF, ack & 0xFFFFFFFF, 5 << 4, f, 64240, 0, 0) + data
        ph = _ip(src) + _ip(dst) + struct.pack("!BBH", 0, 6, len(seg))
        c = _csum(ph + seg)
        return self._l3(src, dst, 6, seg[:16] + struct.pack("!H", c) + seg[18:])

    def write(self):
        out = bytearray()
        def block(t, body):
            ln = 12 + len(body)
            out.extend(struct.pack("<II", t, ln) + body + struct.pack("<I", ln))
        block(0x0A0D0D0A, struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1))
        block(1, struct.pack("<HHI", 1, 0, 65535))
        for ts, data in self.frames:
            pad = b"\0" * (-len(data) % 4)
            block(6, struct.pack("<IIIII", 0, ts >> 32, ts & 0xFFFFFFFF, len(data), len(data)) + data + pad)
        return bytes(out)


class Session:
    """A TCP conversation with sequence tracking. Returns frame numbers."""
    def __init__(self, cap, cli, cport, srv, sport, rng):
        self.c, self.cli, self.cp, self.srv, self.sp = cap, cli, cport, srv, sport
        self.cs, self.ss = rng.getrandbits(32), rng.getrandbits(32)

    def open(self, rtt=20000):
        a = self.c.tcp(self.cli, self.cp, self.srv, self.sp, self.cs, 0, "S"); self.c.tick(rtt / 2)
        self.c.tcp(self.srv, self.sp, self.cli, self.cp, self.ss, self.cs + 1, "SA"); self.c.tick(rtt / 2)
        self.cs += 1; self.ss += 1
        self.c.tcp(self.cli, self.cp, self.srv, self.sp, self.cs, self.ss, "A"); self.c.tick(500)
        return a

    def send(self, data, from_client=True, gap=1000):
        frames = []
        for i in range(0, len(data), 1400):
            chunk = data[i:i + 1400]
            if from_client:
                frames.append(self.c.tcp(self.cli, self.cp, self.srv, self.sp, self.cs, self.ss, "PA", chunk)); self.cs += len(chunk)
            else:
                frames.append(self.c.tcp(self.srv, self.sp, self.cli, self.cp, self.ss, self.cs, "PA", chunk)); self.ss += len(chunk)
            self.c.tick(gap)
        if from_client:
            self.c.tcp(self.srv, self.sp, self.cli, self.cp, self.ss, self.cs, "A")
        else:
            self.c.tcp(self.cli, self.cp, self.srv, self.sp, self.cs, self.ss, "A")
        self.c.tick(gap)
        return frames[0]

    def close(self):
        self.c.tcp(self.cli, self.cp, self.srv, self.sp, self.cs, self.ss, "FA"); self.c.tick(800)
        self.c.tcp(self.srv, self.sp, self.cli, self.cp, self.ss, self.cs + 1, "FA"); self.c.tick(800)
        self.c.tcp(self.cli, self.cp, self.srv, self.sp, self.cs + 1, self.ss + 1, "A"); self.c.tick(800)


def dns_query(qid, name, qtype=1):
    q = b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\0" + struct.pack("!HH", qtype, 1)
    return struct.pack("!HHHHHH", qid, 0x0100, 1, 0, 0, 0) + q


def dns_answer(qid, name, ip):
    q = b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\0" + struct.pack("!HH", 1, 1)
    a = b"\xc0\x0c" + struct.pack("!HHIH", 1, 1, 300, 4) + _ip(ip)
    return struct.pack("!HHHHHH", qid, 0x8180, 1, 1, 0, 0) + q + a


def _ext(t, body):
    return struct.pack("!HH", t, len(body)) + body


def client_hello(sni, rng):
    name = sni.encode()
    exts = _ext(0, struct.pack("!HBH", len(name) + 3, 0, len(name)) + name)
    exts += _ext(10, struct.pack("!HH", 2, 0x001D))
    exts += _ext(13, struct.pack("!HHHH", 6, 0x0403, 0x0804, 0x0401))
    exts += _ext(43, b"\x04\x03\x04\x03\x03")
    exts += _ext(51, struct.pack("!HHH", 36, 0x001D, 32) + rng.randbytes(32))
    body = b"\x03\x03" + rng.randbytes(32) + b"\x20" + rng.randbytes(32) + struct.pack("!HHHH", 6, 0x1301, 0x1302, 0xC02F) + b"\x01\x00"
    body += struct.pack("!H", len(exts)) + exts
    hs = b"\x01" + struct.pack("!I", len(body))[1:] + body
    return b"\x16\x03\x01" + struct.pack("!H", len(hs)) + hs


def server_hello(rng):
    exts = _ext(43, b"\x03\x04") + _ext(51, struct.pack("!HH", 0x001D, 32) + rng.randbytes(32))
    body = b"\x03\x03" + rng.randbytes(32) + b"\x20" + rng.randbytes(32) + struct.pack("!H", 0x1301) + b"\x00" + struct.pack("!H", len(exts)) + exts
    hs = b"\x02" + struct.pack("!I", len(body))[1:] + body
    return b"\x16\x03\x03" + struct.pack("!H", len(hs)) + hs + b"\x14\x03\x03\x00\x01\x01"


def app_data(rng, n):
    return b"\x17\x03\x03" + struct.pack("!H", n) + rng.randbytes(n)


def tls_visit(cap, rng, cli, srv, sni, sizes=((300, 1200), (200, 3000))):
    s = Session(cap, cli, rng.randint(49152, 65000), srv, 443, rng)
    s.open()
    ch = s.send(client_hello(sni, rng))
    s.send(server_hello(rng) + app_data(rng, 900), from_client=False)
    s.send(b"\x14\x03\x03\x00\x01\x01" + app_data(rng, 60))
    for up, down in sizes:
        s.send(app_data(rng, up))
        s.send(app_data(rng, down), from_client=False)
    s.close()
    return ch


# ----- the captures -----
KFL_SITE = ("www.kfl.example", "203.0.113.10")


def kfl_visit():
    """Return (bytes, key frames) for the Computing Core week 4 capture."""
    rng = random.Random(404)
    cap, cli, dns = Capture(1_820_000_000), "10.30.0.25", "10.30.0.2"
    key = {}
    key["dns_query"] = cap.udp(cli, 53001, dns, 53, dns_query(0x4b1d, KFL_SITE[0])); cap.tick(12000)
    key["dns_answer"] = cap.udp(dns, 53, cli, 53001, dns_answer(0x4b1d, *KFL_SITE)); cap.tick(3000)
    s = Session(cap, cli, 51000, KFL_SITE[1], 80, rng)
    key["syn_80"] = s.open()
    key["http_get"] = s.send(f"GET / HTTP/1.1\r\nHost: {KFL_SITE[0]}\r\nUser-Agent: Mozilla/5.0\r\nAccept: */*\r\n\r\n".encode())
    key["http_301"] = s.send(f"HTTP/1.1 301 Moved Permanently\r\nLocation: https://{KFL_SITE[0]}/\r\nContent-Length: 0\r\n\r\n".encode(), from_client=False)
    s.close()
    s = Session(cap, cli, 51002, KFL_SITE[1], 443, rng)
    key["syn_443"] = s.open()
    key["client_hello"] = s.send(client_hello(KFL_SITE[0], rng))
    key["server_hello"] = s.send(server_hello(rng) + app_data(rng, 1100), from_client=False)
    s.send(b"\x14\x03\x03\x00\x01\x01" + app_data(rng, 80))
    for up, down in ((420, 2800), (380, 5200)):
        s.send(app_data(rng, up)); s.send(app_data(rng, down), from_client=False)
    s.close()
    return cap.write(), key


HR_OBJECT = bytes((i * 37 + 11) % 256 for i in range(2048))  # harmless placeholder bytes


def hr_laptop(target_frames=48000):
    rng = random.Random(2027)
    cap, cli, dns = Capture(1_820_100_000), "10.40.12.33", "10.40.0.2"
    sites = [("outlook.office365.com", "52.97.10.10"), ("teams.microsoft.com", "52.112.1.1"), ("www.google.com", "142.250.1.1"),
             ("portal.kfl.example", "203.0.113.10"), ("www.dhl.com", "104.16.1.1")]
    key = {"sni": "updates.cloudsync-cdn.example", "c2": "198.51.100.199", "http_get": None}
    qid, beacon_at, did_get = 1, cap.t, False
    while len(cap.frames) < target_frames:
        if cap.t >= beacon_at:
            qid += 1
            cap.udp(cli, 53000 + qid % 1000, dns, 53, dns_query(qid, key["sni"])); cap.tick(9000)
            cap.udp(dns, 53, cli, 53000 + qid % 1000, dns_answer(qid, key["sni"], key["c2"])); cap.tick(2000)
            tls_visit(cap, rng, cli, key["c2"], key["sni"], sizes=((310, 180),))
            beacon_at = cap.t + int(60_000_000 * rng.uniform(0.85, 1.15))
            if not did_get and len(cap.frames) > target_frames // 3:
                s = Session(cap, cli, 52555, "203.0.113.91", 80, rng); s.open()
                key["http_get"] = s.send(b"GET /stage2/cfg.bin HTTP/1.1\r\nHost: 203.0.113.91\r\nUser-Agent: Microsoft BITS/7.8\r\nAccept: */*\r\n\r\n")
                s.send(b"HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: 2048\r\n\r\n" + HR_OBJECT, from_client=False)
                s.close(); did_get = True
        name, ip = rng.choice(sites)
        qid += 1
        cap.udp(cli, 53000 + qid % 1000, dns, 53, dns_query(qid, name)); cap.tick(8000)
        cap.udp(dns, 53, cli, 53000 + qid % 1000, dns_answer(qid, name, ip)); cap.tick(1500)
        tls_visit(cap, rng, cli, ip, name, sizes=tuple((rng.randint(80, 400), rng.randint(200, 1300)) for _ in range(rng.randint(1, 3))))
        cap.tick(rng.randint(500_000, 6_000_000))
    return cap.write(), key


def branch_login():
    rng = random.Random(77)
    cap, cli = Capture(1_820_200_000), "10.20.5.14"
    key = {}
    s = Session(cap, cli, 50100, "192.0.2.50", 21, rng); s.open()
    s.send(b"220 KFL depot FTP ready\r\n", from_client=False)
    key["ftp_user"] = s.send(b"USER depot-upload\r\n")
    s.send(b"331 Password required\r\n", from_client=False)
    key["ftp_pass"] = s.send(b"PASS SAMPLE-not-real\r\n")
    s.send(b"230 Login successful\r\n", from_client=False)
    s.send(b"QUIT\r\n"); s.send(b"221 Goodbye\r\n", from_client=False); s.close()
    cap.tick(4_000_000)
    s = Session(cap, cli, 50102, "192.0.2.51", 80, rng); s.open()
    tok = base64.b64encode(b"camera-admin:SAMPLE-cam-not-real").decode()
    key["http_basic"] = s.send(f"GET /admin/ HTTP/1.1\r\nHost: 192.0.2.51\r\nAuthorization: Basic {tok}\r\nUser-Agent: Mozilla/5.0\r\n\r\n".encode())
    s.send(b"HTTP/1.1 200 OK\r\nContent-Length: 12\r\n\r\ncamera admin", from_client=False); s.close()
    return cap.write(), key


def printer():
    rng = random.Random(9100)
    cap, p = Capture(1_820_300_000), "10.40.50.9"
    for i in range(6):
        s = Session(cap, "10.40.0.10", 50200 + i, p, 9100, rng); s.open()
        s.send(b"\x1b%-12345X@PJL JOB NAME=\"invoice\"\r\n" + rng.randbytes(1200)); s.close()
        cap.tick(30_000_000)
        if i in (2, 4):
            s = Session(cap, p, 40000 + i, "203.0.113.40", 9100, rng); s.open()
            s.send(b"\x1b%-12345X@PJL INFO STATUS\r\n" + rng.randbytes(600)); s.close()
    return cap.write(), {"unexpected": "203.0.113.40:9100", "expected": "10.40.0.10"}


def sha256(b):
    return hashlib.sha256(b).hexdigest()
