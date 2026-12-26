---
id: m1-models-encapsulation
lang: en
title: "The TCP/IP model and encapsulation"
minutes: 120
outcomes:
  - "Explain what each layer of the TCP/IP model is responsible for, and what it refuses to care about."
  - "Peel a real captured frame into its layers, byte by byte."
  - "Calculate header overhead and explain why small packets are expensive."
  - "Use the layers to say where a fault can and cannot be."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura, Network Lead, KFL Group
**Subject:** Before you touch a cable

Last week two technicians argued for an hour about why the Kenema warehouse could not open the order system. One kept saying "the network is down". The other could ping the server. They were both describing the truth, and neither had the words to see how.

The words are the layers. I want you to be able to look at one captured packet and tell me what each part of it is for and who reads it. Take it apart with your own program, not a diagram.

## Concept

### Why a network is built in layers

Sending an order from a phone in Kenema to a server in Freetown needs many separate problems solved: turning bits into signals, getting across one piece of cable, finding a path between cities, making sure nothing is lost, and agreeing what an order looks like. If one program solved all of them, changing the cable would mean rewriting the order system.

So the work is split into layers. Each layer offers a service to the one above and uses the one below, and it does not look inside what it carries. That is why the same web page works over fibre, Wi-Fi and a phone network without knowing which one it is on.

| Layer | Question it answers | Address it uses | Unit | Examples | Who reads it |
|---|---|---|---|---|---|
| Application | What does the message mean? | names, URLs | message | HTTP, DNS, SMTP | the program |
| Transport | Which program, and did it all arrive? | port number | segment (TCP) or datagram (UDP) | TCP, UDP | the two end machines |
| Internet | Which machine, anywhere in the world? | IP address | packet | IPv4, IPv6, ICMP | every router on the way |
| Link | Which device on this one cable or Wi-Fi? | MAC address | frame | Ethernet, Wi-Fi | the next device only |

You will also hear about the seven-layer OSI model. It is mostly used today for its numbers: "layer 2" means the link layer, "layer 3" means IP, "layer 4" means TCP and UDP, and "layer 7" means the application. Engineers use those numbers every day, so learn them.

### Encapsulation: envelopes inside envelopes

When a program sends data, each layer adds its own header in front and passes the result down. TCP puts port numbers and a sequence number in front of the data. IP puts the two machine addresses in front of that. Ethernet puts the two MAC addresses in front of that. At the other end each layer reads its own header, removes it, and hands the rest up.

Two facts follow, and most of networking rests on them.

1. **The IP addresses stay the same from end to end, but the MAC addresses change at every router.** A frame only lives on one link. A router removes the old frame, looks at the IP address, and builds a new frame for the next link. (Address translation, in week 7, is the deliberate exception for IP addresses.)
2. **Each header says what comes next.** Ethernet type `0x0800` means "IPv4 inside". IP protocol 6 means "TCP inside", 17 means UDP and 1 means ICMP. TCP port 443 means "probably HTTPS inside". Without these fields a receiver could not know how to read the bytes.

### The price of headers

A minimal Ethernet, IPv4 and TCP stack costs 14 + 20 + 20 = 54 bytes. Carrying 1,460 bytes of a file, that is under 4 percent. Carrying the single character you typed into a remote terminal, it is 98 percent. This is why many small messages are far more expensive than one large one, and why Ethernet's usual limit of 1,500 bytes per packet, called the **MTU**, matters so much later when we add tunnels.

## Watch it done

Aminata saves one frame from a capture as hexadecimal and peels it with a 30-line program. The output is real:

```text
Ethernet   72 bytes  02:00:00:00:00:01 -> 02:00:00:00:00:02  type 0x0800
IPv4       58 bytes  10.20.1.10 -> 10.20.2.20  ttl 64  protocol 6
TCP        38 bytes  port 50000 -> 80  seq 1000 ack 2000  PSH+ACK
Data       18 bytes  b'GET / HTTP/1.1\r\n\r\n'

Overhead: 54 bytes of headers to carry 18 bytes of data
```

She reads it from the outside in. "Each line is shorter than the one above, because one envelope has come off: 72, 58, 38, 18. The type says IPv4, so I know how to read the next 20 bytes. Protocol 6 says TCP. Port 80 says web. And look at the addresses: the sender is in 10.20.1 and the server in 10.20.2. Those are different networks, so MAC address ending 02 is not the server. It is the router."

That last sentence is the one the two technicians were missing.

## Lab

**1. Build the peeler.** Save this as `peel.py`. Type the `peel` function yourself rather than pasting it: every line matches one field of a header.

Save this as `peel.py`:

```python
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
```

**2. Run it** with `python3 peel.py` and match the output above.

**3. Prove you understand the offsets.** Find these by counting bytes in the hex, then confirm with the program: the time-to-live (byte 23 of the frame, counting from 1), the IP protocol number, and the destination port.

**4. Capture your own frame.** In one terminal run `sudo tcpdump -i any -c 1 -xx 'tcp port 80 and tcp[13] & 8 != 0'`. In another run `curl http://example.com/`. The filter keeps only segments that carry data. On `-i any`, Linux replaces the Ethernet header with its own; use your real interface name (find it with `ip -br link`) so that byte 1 is the start of Ethernet. Paste the hex digits into `python3 peel.py ...`.

**5. Extend it.** Add UDP (protocol 17: source port, destination port, length and checksum, two bytes each) and ICMP (protocol 1: type and code, one byte each). Test each with a frame you captured.

**6. Write the hand-over note.** One page for the two technicians: what a working ping proves, layer by layer, and what it does not prove about the order system.

## Common mistakes

- **"The destination MAC is the server's."** Only if the server is on your own subnet. Otherwise it is your router's.
- **Confusing length fields.** The IP total length does not include the Ethernet header. The frame can also be longer than IP says, because Ethernet pads short frames to 60 bytes. That is why the program cuts the segment at `total`.
- **Assuming the IP header is 20 bytes.** It usually is, but options can make it longer. Read the header length field.
- **"Ping works, so the network is fine."** Ping tests layers 2 and 3 using ICMP. A firewall can allow ping and block port 443, or the reverse.

## Go deeper

The layers are a design argument, not a law of nature. The **end-to-end principle** says that a function such as reliable delivery can only be completed correctly by the two ends, so the middle of the network should stay simple. That choice let the internet carry applications nobody had imagined.

Real systems also break the layers on purpose. Firewalls read ports, which belong to layer 4. Address translation rewrites layers 3 and 4 in the middle. QUIC, the transport under HTTP/3, runs inside UDP and encrypts most of its own headers, partly so that devices in the middle cannot depend on them. When you meet a strange fault, ask which device is reading a layer it does not own.

**Think it through:** TCP already has a checksum and so does Ethernet. Why keep both? (Ethernet's is checked and rebuilt on every link, so it cannot catch a router that corrupts data in its own memory. TCP's covers the whole journey but is weak. Applications that care, such as backups, add their own hash.)

## Check yourself

1. A frame of 1,514 bytes carries a full IPv4 and TCP packet with no options. How much data is inside?
2. A packet crosses three routers. How many different Ethernet frames carried it?
3. You see Ethernet type `0x0806`. Is there an IP address in the header after it?

**Answers.** 1: 1,514 - 54 = 1,460 bytes. 2: four, one per link. 3: that type is ARP, which has no IP header, although it does carry IP addresses as data.

## Your variation

Add a mode to `peel.py` that reads every packet from a capture file saved by `tcpdump -w`. The file has a 24-byte header, then a 16-byte header before each packet whose third 4-byte number is the captured length. Print one summary line per packet. You will have written a very small version of Wireshark.

## Workplace note

In an incident, the engineer people trust is the one who can say "layer 3 is proven, layer 4 is not" while others say "it is down". That one sentence halves the search.
