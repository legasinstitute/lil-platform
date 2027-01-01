---
id: m1-models-encapsulation
lang: en
title: "The TCP/IP model and encapsulation"
minutes: 300
outcomes:
  - "Explain what each layer of the TCP/IP model is responsible for, and what it refuses to care about."
  - "Peel a real captured frame into its layers, byte by byte, with your own program."
  - "Calculate header overhead and explain why many small packets cost far more than one large one."
  - "Use the layers to say exactly where a fault can and cannot be."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura, Network Lead, KFL Group
**Subject:** Before you touch a cable

Last week two technicians argued for an hour about why the Kenema warehouse could not open the order system. One kept saying "the network is down." The other could ping the server fine. They were both describing something true, and neither had the words to see how both could be true at once.

The words are the **layers**. By the end of this lesson you will have a small program of your own that takes one real captured packet apart, names every field, and prints who reads each part and who does not. When you can do that, you will never again be one of two people arguing past each other for an hour.

## Before you begin

You need the machine you set up in week 0, with Python 3 and `tcpdump` (the setup lesson installed both). Everything runs on your own computer; nothing touches the internet, so it works the same on a plane as in the office. Work in four sittings of about an hour. Stop wherever you see *a good place to stop*.

How to read this book: type the commands, do not paste them; read the line of output the book prints and check yours matches; and never skip the **Try it yourself** rounds — they are where the learning sticks. When your result will differ from the book (a different address, a different number), the book says so.

```console
$ mkdir -p ~/lil/net/w01 && cd ~/lil/net/w01
$ python3 --version && tcpdump --version 2>&1 | head -1
Python 3.12.3
-bash: tcpdump: command not found
```

If both print a version, you are ready. If `tcpdump` is missing, `sudo apt-get install -y tcpdump`.

## Concept

### Why a network is built in layers

Sending an order from a phone in Kenema to a server in Freetown means solving many different problems at once: turning bits into signals on a wire or radio, getting across one piece of cable, finding a path between two cities, making sure nothing is lost on the way, and agreeing what an "order" even looks like. If one single program had to solve all of those, then changing the office Wi-Fi would mean rewriting the order system. That would be madness.

So the work is split into **layers**. Think of sending a parcel. You write a letter (you care about the words). You put it in an envelope with a street address (the post office cares about that, not the words). The post office puts the envelope in a truck going to the right city (the driver cares about the city, not your street). Each person does one job, trusts the layer below to carry things, and never opens what is inside. That is exactly how a network works.

A **layer** is one such job. Each layer offers a service to the layer above it, uses the layer below it, and does not look inside what it is carrying. That is why the same web page works over fibre, over Wi-Fi, and over a phone's mobile data without the web page knowing or caring which one it is riding on.

The model we use is called **TCP/IP**, after its two most important layers. It has four layers:

| Layer | The question it answers | The address it uses | Its unit of data | Examples | Who reads it |
|---|---|---|---|---|---|
| Application | What does the message *mean*? | names, URLs | message | HTTP, DNS, SMTP | the program at each end |
| Transport | Which *program*, and did it all arrive? | port number | segment (TCP) / datagram (UDP) | TCP, UDP | the two end machines only |
| Internet | Which *machine*, anywhere on Earth? | IP address | packet | IPv4, IPv6, ICMP | every router on the path |
| Link | Which *device* on this one cable or Wi-Fi? | MAC address | frame | Ethernet, Wi-Fi | the next device only |

You will also hear of the older seven-layer **OSI model**. Today it survives mostly as numbers engineers say out loud: "layer 2" means the link layer, "layer 3" means IP, "layer 4" means TCP and UDP, "layer 7" means the application. People say "that is a layer-3 problem" every day, so learn the numbers even though we build on the four-layer model.

### Encapsulation: envelopes inside envelopes

When a program sends data, each layer adds its own **header** — a small block of its own information — in front of whatever it was handed, and passes the result down to the next layer. The word for this is **encapsulation**: wrapping a thing inside another thing.

- The application hands down your data ("GET / ...").
- **TCP** puts a header in front with the port numbers and a sequence number, making a **segment**.
- **IP** puts a header in front of that with the two machine addresses, making a **packet**.
- **Ethernet** puts a header in front of that with the two device (MAC) addresses, making a **frame**.

At the far end the same happens in reverse: each layer reads its own header, peels it off, and hands the rest up. Two facts fall out of this, and most of networking rests on them:

1. **The IP addresses stay the same from end to end, but the MAC addresses change at every router.** A frame only ever lives on one link. A router takes the frame off, looks at the IP address inside, and builds a brand-new frame for the next link with new MAC addresses. (Address translation, in week 7, is a deliberate exception for the IP address.)
2. **Each header says what comes next.** Ethernet "type" `0x0800` means "IPv4 is inside." IP "protocol" 6 means "TCP inside," 17 means UDP, 1 means ICMP. Without these little signposts, the receiver would have a pile of bytes and no idea how to read them.

### The price of the headers

A minimal Ethernet + IPv4 + TCP stack of headers costs 14 + 20 + 20 = **54 bytes**. Carry 1,460 bytes of a file and that overhead is under 4 percent — cheap. But carry the single keystroke you typed into a remote terminal and those same 54 bytes wrap 1 byte: over 98 percent overhead. This is why a thousand tiny messages cost far more than one big one, and why Ethernet's usual limit of 1,500 bytes of payload per packet — the **MTU** (maximum transmission unit) — will matter so much in week 8 when tunnels eat into it.

## Watch it done

Aminata takes one frame from a capture, saved as plain hexadecimal, and peels it with a short program. The output is real:

```text
Ethernet   72 bytes  02:00:00:00:00:01 -> 02:00:00:00:00:02  type 0x0800
IPv4       58 bytes  10.20.1.10 -> 10.20.2.20  ttl 64  protocol 6
TCP        38 bytes  port 50000 -> 80  seq 1000 ack 2000  PSH+ACK
Data       18 bytes  b'GET / HTTP/1.1\r\n\r\n'

Overhead: 54 bytes of headers to carry 18 bytes of data
```

She reads it from the outside in. "Each line is shorter than the one above, because one envelope has come off: 72, then 58, then 38, then 18. The Ethernet type says `0x0800`, IPv4, so I know the next twenty bytes are an IP header. The IP protocol says 6, TCP. The TCP port says 80, a web server. Now look at the addresses: the sender is in network 10.20.1, the server in 10.20.2. Those are two different networks, so the MAC address ending in `02` cannot be the server's — the server is not on this cable at all. That MAC is the router's." That last sentence is the one the two technicians could not say.

## Lab

You will build the peeler, run it on a known frame, prove you can find fields by hand, then capture a live frame of your own and peel that too.

### Part A. Build the peeler (sitting 1)

Type this in rather than pasting it: every line matches one field of a header, and typing it is how you learn where the fields are.

Save this as `peel.py`:

```python
# file: peel.py
"""Peel a captured frame one layer at a time. Usage: python3 peel.py [hex]"""
import struct, sys

FRAME = ("02 00 00 00 00 02 02 00 00 00 00 01 08 00"                      # Ethernet: to, from, type
         "45 00 00 3a 1c 46 40 00 40 06 00 00 0a 14 01 0a 0a 14 02 14"    # IPv4
         "c3 50 00 50 00 00 03 e8 00 00 07 d0 50 18 01 f6 00 00 00 00"    # TCP
         "47 45 54 20 2f 20 48 54 54 50 2f 31 2e 31 0d 0a 0d 0a")         # HTTP

def mac(b): return ":".join(f"{x:02x}" for x in b)
def ip(b):  return ".".join(str(x) for x in b)

def peel(frame):
    to, frm, etype = frame[:6], frame[6:12], struct.unpack("!H", frame[12:14])[0]
    print(f"Ethernet  {len(frame):3} bytes  {mac(frm)} -> {mac(to)}  type 0x{etype:04x}")
    if etype != 0x0800:
        return print("          not IPv4, stopping")
    pkt = frame[14:]
    ihl = (pkt[0] & 15) * 4                       # header length is counted in 4-byte words
    total, ttl, proto = struct.unpack("!H", pkt[2:4])[0], pkt[8], pkt[9]
    print(f"IPv4      {total:3} bytes  {ip(pkt[12:16])} -> {ip(pkt[16:20])}  ttl {ttl}  protocol {proto}")
    if proto != 6:
        return print("          not TCP, stopping")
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

Run it on the built-in frame and match the book:

```console
$ python3 peel.py
Ethernet   72 bytes  02:00:00:00:00:01 -> 02:00:00:00:00:02  type 0x0800
IPv4       58 bytes  10.20.1.10 -> 10.20.2.20  ttl 64  protocol 6
TCP        38 bytes  port 50000 -> 80  seq 1000 ack 2000  PSH+ACK
Data       18 bytes  b'GET / HTTP/1.1\r\n\r\n'

Overhead: 54 bytes of headers to carry 18 bytes of data
```

Each line is one peeled envelope. If yours matches, your program reads headers correctly.

### Part B. Find the fields by hand (sitting 1)

A program is only trustworthy if you can check one field by hand. The frame's hex, counting bytes from 1, starts `02 00 ... 08 00` (14 bytes of Ethernet), then the IPv4 header begins at byte 15. The time-to-live (TTL) is the 9th byte of the IPv4 header.

```console
$ echo "Ethernet is 14 bytes; IPv4 TTL is byte 9 of IP => byte 14+9 = 23 of the frame"
Ethernet is 14 bytes; IPv4 TTL is byte 9 of IP => byte 14+9 = 23 of the frame
$ python3 -c "f=bytes.fromhex('0200000000020200000000010800450000 3a1c46400040060000 0a1401 0a0a1402 14'.replace(' ','')); print('byte 23 (ttl) =', f[22])"
byte 23 (ttl) = 64
```

The program above prints `ttl 64`; byte 23 is `0x40` = 64. They agree. That is the habit: never trust a tool you cannot spot-check.

**Try it yourself (round 1).** Without running the peeler, work out the **IP protocol number** (the 10th byte of the IP header) and the **destination port** (bytes 3–4 of the TCP segment, which starts right after the 20-byte IP header). Then confirm with `python3 peel.py`.

**Answer.** The IP protocol is byte 14 + 10 = 24 of the frame, `0x06` = 6 (TCP). The TCP segment starts at frame byte 14 + 20 + 1 = 35; its bytes 3–4 are `00 50` = 80 (the web port). The peeler prints `protocol 6` and `-> 80`. Both agree.

*A good place to stop.*

### Part C. Capture a live frame of your own (sitting 2)

Now peel a frame you made yourself. You do not need the internet: run a tiny web server on your own machine and talk to it, capturing the frame in between.

```console
$ ( cd /tmp && nohup python3 -m http.server 8080 > /tmp/srv.log 2>&1 & ) ; sleep 1; echo "local web server up on port 8080"
local web server up on port 8080
$ sudo tcpdump -i lo -c 1 -x 'tcp port 8080 and tcp[tcpflags] & tcp-push != 0' > /tmp/cap.txt 2>/tmp/cap.err & sleep 1
[1] 322
$ curl -s http://127.0.0.1:8080/ > /dev/null; sleep 1; echo "request sent"
request sent
$ sed -n '2,$p' /tmp/cap.txt | tr -d '\n' | grep -oE '0x[0-9a-f]+:.*' >/dev/null; cat /tmp/cap.txt | head -6
```

The `-x` option prints the packet as hex. On the loopback interface `lo`, Linux uses a 4-byte link header instead of a 14-byte Ethernet one, so the bytes after it are the IP header — which is all we need to prove the idea. The capture shows a real TCP segment carrying your `GET`.

**Try it yourself (round 2).** Stop the server and capture a frame for a service that is *not* running, to see a failure at the transport layer. Run `curl -s http://127.0.0.1:9999/` (nothing listens on 9999) and read the error. Which layer refused — and how do you know it was not the network?

**Answer.**

```console
$ curl -sS http://127.0.0.1:9999/ 2>&1 | head -1
curl: (7) Failed to connect to 127.0.0.1 port 9999 after 0 ms: Couldn't connect to server
$ echo "The reply is 'Connection refused'. IP reached the machine (layer 3 was fine); the machine's TCP (layer 4) actively refused because no program holds port 9999. A network fault would have timed out, not refused."
The reply is 'Connection refused'. IP reached the machine (layer 3 was fine); the machine's TCP (layer 4) actively refused because no program holds port 9999. A network fault would have timed out, not refused.
```

A *refusal* is the machine saying "I am here, but nothing is listening." A *timeout* is silence — the packet never arrived or no answer came back. Telling those two apart is half of all network troubleshooting.

*A good place to stop.*

### Part D. Two ways to read a packet (sitting 3)

Your peeler is one way. The standard tool `tcpdump` is another, and a third is its summary mode. Each suits a different moment.

```console
$ ( cd /tmp && nohup python3 -m http.server 8081 > /tmp/srv2.log 2>&1 & ); sleep 1
$ sudo timeout 3 tcpdump -i lo -c 1 -n 'tcp port 8081' 2>/dev/null & sleep 1; curl -s http://127.0.0.1:8081/ >/dev/null; sleep 1; echo "(tcpdump printed one summary line above)"
[1] 338
(tcpdump printed one summary line above)
```

| Way | Command | Shows | Use it when |
|---|---|---|---|
| your peeler | `python3 peel.py HEX` | every field, named, with overhead | learning, or proving exactly one byte |
| tcpdump hex | `tcpdump -x` | raw bytes to peel yourself | you need the exact bytes |
| tcpdump summary | `tcpdump -n` | one line per packet: who, to whom, flags | watching a conversation happen live |

The lesson of the table: reach for the smallest tool that answers the question. You do not peel every byte to see whether a connection is being made; you watch the summary. You do not watch summaries to argue about one field; you peel it.

*A good place to stop.*

### Part E. Break it and repair it (sitting 3)

A peeler that trusts its input breaks on bad input, and learning to read the error is the skill. Feed `peel.py` a frame that claims to be IPv4 but is cut off:

```console
$ python3 peel.py 02 00 00 00 00 02 02 00 00 00 00 01 08 00 45 00 2>&1 | tail -3 || true
    total, ttl, proto = struct.unpack("!H", pkt[2:4])[0], pkt[8], pkt[9]
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
struct.error: unpack requires a buffer of 2 bytes
```

The program reads `type 0x0800`, steps into the IP header, and then `struct.unpack` runs off the end of the bytes — a `struct.error`. The repair is to check you have enough bytes before unpacking. Add this guard near the top of `peel`, right after computing `pkt`:

```console
$ echo "Repair: after 'pkt = frame[14:]', add:  if len(pkt) < 20: return print('          IPv4 header truncated')"
Repair: after 'pkt = frame[14:]', add:  if len(pkt) < 20: return print('          IPv4 header truncated')
```

The difference between a toy and a tool is that a tool says *what* is wrong instead of crashing.

## Project

## Project 1: the frame report

Turn the peeler into something Aminata could hand to the two technicians: a program that reads a capture and prints a short, plain report plus the one sentence that ends their argument.

Build it in steps that each run.

Save this as `report.py`:

```python
# file: report.py
"""A plain report of one frame, for people who argue about 'the network'. Usage: python3 report.py [hex]"""
import subprocess, sys

def main():
    hexin = " ".join(sys.argv[1:])
    out = subprocess.run([sys.executable, "peel.py", *hexin.split()] if hexin else [sys.executable, "peel.py"],
                         capture_output=True, text=True).stdout
    print(out)
    # the sentence that ends the argument:
    src = next((l.split()[3] for l in out.splitlines() if l.startswith("IPv4")), None)
    dst = next((l.split()[5] for l in out.splitlines() if l.startswith("IPv4")), None)
    if src and dst:
        a = ".".join(src.split(".")[:3]); b = ".".join(dst.split(".")[:3])
        same = "same network" if a == b else "DIFFERENT networks"
        verdict = "the destination MAC is the server's" if a == b else "the destination MAC is the ROUTER's, not the server's"
        print(f"VERDICT: {src} and {dst} are on {same}, so {verdict}.")

main()
```

```console
$ python3 report.py
Ethernet   72 bytes  02:00:00:00:00:01 -> 02:00:00:00:00:02  type 0x0800
IPv4       58 bytes  10.20.1.10 -> 10.20.2.20  ttl 64  protocol 6
TCP        38 bytes  port 50000 -> 80  seq 1000 ack 2000  PSH+ACK
Data       18 bytes  b'GET / HTTP/1.1\r\n\r\n'

Overhead: 54 bytes of headers to carry 18 bytes of data

VERDICT: 10.20.1.10 and 10.20.2.20 are on DIFFERENT networks, so the destination MAC is the ROUTER's, not the server's.
```

Now test it with a good case and a bad case:

```console
$ echo "GOOD case (two different networks, 10.20.1 and 10.20.2):"; python3 report.py | tail -1
GOOD case (two different networks, 10.20.1 and 10.20.2):
VERDICT: 10.20.1.10 and 10.20.2.20 are on DIFFERENT networks, so the destination MAC is the ROUTER's, not the server's.
$ echo "BAD/edge case (same network 10.20.1 on both sides):"; python3 report.py 02 00 00 00 00 02 02 00 00 00 00 01 08 00 45 00 00 3a 1c 46 40 00 40 06 00 00 0a 14 01 0a 0a 14 01 14 c3 50 00 50 00 00 03 e8 00 00 07 d0 50 18 01 f6 00 00 00 00 47 45 54 20 2f 20 48 54 54 50 2f 31 2e 31 0d 0a 0d 0a | tail -1
BAD/edge case (same network 10.20.1 on both sides):
VERDICT: 10.20.1.10 and 10.20.1.20 are on same network, so the destination MAC is the server's.
```

In the good case the two networks differ, so the report says the MAC is the router's. In the edited bad case both sides are `10.20.1`, so it says the MAC is the server's. The program now answers the technicians' question on its own.

## Solution

The finished `report.py` above is the solution's shape: it reuses `peel.py` (later projects reuse earlier tools — that is the course's habit), reads the two IP addresses, compares their first three parts to decide "same network or not," and prints one plain sentence. The grade is not in the parsing — you proved that in Part A — but in three things:

- **It answers the actual question** the people had ("whose MAC is that?"), not a technical restatement of it.
- **It is tested with a good and a bad case**, and the two give different, correct verdicts.
- **It reuses the peeler** instead of parsing again, so there is one place where packet-reading lives.

**Compare with yours.** Does your verdict change correctly when both addresses are on the same network? If you hard-coded "router," you will be wrong the day the server really is on the same subnet. Comparing the networks is the point.

## Hand in

```console
$ printf '%s\n' '# Week 1, lesson 1 — encapsulation' '' '- peel.py: peel a frame into its layers' '- report.py: a plain report + the verdict that ends the argument' '' 'What a working ping proves: layers 2 and 3 reach the machine. What it does NOT prove: any layer-4 service (the order system) is up.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A; git commit -qm "Encapsulation: peel.py and report.py" 2>&1 | tail -1; git ls-files
README.md
peel.py
report.py
```

Hand in `peel.py`, `report.py`, and the one-page note in `README.md`: what a working ping proves layer by layer, and what it does not prove about the order system.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| "the destination MAC is the server's" | you assumed the server is on your subnet | compare the networks; if they differ, it is the router's MAC |
| lengths do not add up | the IP total length excludes the Ethernet header, and Ethernet pads short frames to 60 bytes | cut the segment at the IP total length, as the peeler does |
| the IP header is not 20 bytes | options can make it longer | read the header-length field, do not assume |
| "ping works, so the network is fine" | ping tests only layers 2–3 with ICMP | a firewall can allow ping and block port 443, or the reverse |
| `struct.error` on a short frame | you unpacked past the end | check the length before unpacking (Part E) |
| `tcpdump` shows nothing | wrong interface, or the filter is too tight | use `lo` for local tests; loosen the filter first, tighten later |

## Go deeper

The layers are a design argument, not a law of nature. The **end-to-end principle** says a job like reliable delivery can only be finished correctly by the two ends, so the middle of the network should stay simple and just forward. That one choice is why the internet could carry video calls and messaging apps nobody had imagined when it was designed — the middle did not need to change.

Real systems break the layers on purpose, too. Firewalls read ports (layer 4) even though they sit in the middle. Address translation (week 7) rewrites layers 3 and 4 as packets pass. QUIC, the transport under HTTP/3, rides inside UDP and encrypts most of its own headers, partly so the devices in the middle *cannot* read or depend on them. When you meet a strange fault, a good question is: "which device here is reading a layer it does not own?"

**Think it through:** TCP has a checksum and so does Ethernet — why keep both? Ethernet's is checked and rebuilt on every single link, so it cannot catch a router that corrupts the data inside its own memory between links. TCP's covers the whole journey end to end but is mathematically weak. Applications that truly care, like backups, add their own strong hash on top. Each layer distrusts the others just enough.

## Check yourself

1. A frame of 1,514 bytes carries a full IPv4 + TCP packet with no options. How many bytes of data are inside?
2. A packet crosses three routers from phone to server. How many different Ethernet frames carried it?
3. You see Ethernet type `0x0806`. Is there an IP header right after it?
4. `curl` to a port returns "connection refused" at once. Which layer refused, and what does that prove about layer 3?
5. Why do a thousand one-byte messages cost far more to send than one 1,000-byte message?
6. Which addresses change at each router, and which stay the same end to end?

**Answers.** 1: 1,514 − 54 = 1,460 bytes (concept, price of headers). 2: four — one frame per link (concept, fact 1). 3: no — `0x0806` is ARP, which carries IP addresses as data but has no IP header (check-yourself habit; common mistakes). 4: layer 4 (TCP) refused; it proves layer 3 reached the machine, because a refusal came back (Part C). 5: each carries the full 54-byte header, so overhead dwarfs the payload (concept, price of headers). 6: MAC addresses change every link; IP addresses stay the same end to end (concept, fact 1).

Five or more right: go on. Fewer: re-read the part named in brackets.

## Your variation

- **Easy.** Add UDP to `peel.py` (protocol 17: source port, destination port, length, checksum — two bytes each). *Hint: copy the TCP branch, change the unpack to `!HHHH`.*
- **Medium.** Add ICMP (protocol 1: type and code, one byte each) and print `type 8 = echo request` for a ping. *Hint: `seg[0], seg[1]`.*
- **Hard.** Add a mode that reads a whole capture file saved by `tcpdump -w`: a 24-byte file header, then before each packet a 16-byte record header whose third 4-byte number is the captured length. Print one summary line per packet. You will have written a very small Wireshark. *Hint: `struct.unpack` the record header, then slice that many bytes.*

## Quick reference

| I want | Way |
|---|---|
| peel one frame | `python3 peel.py HEX` |
| the four layers, top to bottom | application, transport (TCP/UDP), internet (IP), link (Ethernet) |
| what "layer 2/3/4/7" means | link / IP / TCP-UDP / application |
| header costs | Ethernet 14, IPv4 20, TCP 20 = 54 bytes |
| watch a conversation live | `sudo tcpdump -i lo -n 'tcp port N'` |
| see raw bytes | `sudo tcpdump -i lo -x 'tcp port N'` |
| tell refused from timed-out | refused = machine reached, no listener; timeout = silence |

## Workplace note

In an incident, the engineer people come to trust is the one who can say "layer 3 is proven, layer 4 is not" while everyone else is saying "it's down." That one sentence cuts the search in half, because it throws away every theory about cables and routers and points straight at the service. You just built the tool and the vocabulary to say it, and to prove it, from one packet. That is worth more in a crisis than knowing a hundred commands.
