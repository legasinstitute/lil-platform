---
id: m1-ip-binary
lang: en
title: "IP addresses, binary and CIDR"
minutes: 150
outcomes:
  - "Convert between dotted and binary addresses and explain why the mask works."
  - "Find the network, broadcast and usable range of any address by hand."
  - "Decide whether two machines are on the same network the way a computer does."
  - "Recognise private, loopback, link-local and other special ranges."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Same network or not?

A technician set a printer to 10.20.5.130 with mask 255.255.255.192 and a laptop to 10.20.5.120 with the same mask. They are on the same switch and cannot talk. He has replaced the cable twice.

It is not the cable. I need you to see why in ten seconds, by hand, and then to write the tool that shows the others — and to prove your tool is right against a source nobody can argue with.

## Before you begin

This lesson needs only Python 3 and a pen. No network lab, no root — every tool here is arithmetic on a 32-bit number, and you can run all of it on any machine.

```console
$ mkdir -p ~/lil/net/w02-addressing && cd ~/lil/net/w02-addressing
$ python3 --version
Python 3.13.18
```

One thing to understand before the detail: an IP address is **not** four separate numbers. It is a single 32-bit number that we *write* as four bytes because thirty-two ones and zeros are unreadable. Everything in this lesson — the mask, the network, the broadcast, the "same network?" decision — is a bitwise operation on that one number. Hold onto that and the rest follows.

The one idea to carry in: **never guess a network boundary.** Count the block. By the end you will do it in your head, and your `cidr.py` will do it for the cases too big to hold in your head.

## Concept

### An address is one number

An IPv4 address is 32 bits. We write it as four numbers from 0 to 255 only because the binary is hard to read. Each of the four is one byte, with these place values:

| 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

That row is 128 + 2 = 130. To go the other way, subtract the largest place value that fits, write a 1, and repeat. These are worth memorising, because masks are built from them:

| Decimal | Binary | Ones | As a mask byte |
|---|---|---|---|
| 128 | 10000000 | 1 | /25 boundary |
| 192 | 11000000 | 2 | /26 boundary |
| 224 | 11100000 | 3 | /27 boundary |
| 240 | 11110000 | 4 | /28 boundary |
| 248 | 11111000 | 5 | /29 boundary |
| 252 | 11111100 | 6 | /30 boundary |
| 254 | 11111110 | 7 | /31 boundary |
| 255 | 11111111 | 8 | full byte |

Practise until 192 is `11000000` and 240 is `11110000` without thinking.

### The mask splits the number in two

The first part of an address names the **network**; the rest names the **host** on it. The mask says where the split falls: ones cover the network part, zeros the host part. `255.255.255.192` is 26 ones followed by 6 zeros, which we write as `/26`. That is CIDR notation.

The computer finds the network with a bitwise **AND**: the result bit is 1 only where both input bits are 1. Everything under the mask's ones survives; everything under the zeros becomes 0.

```text
address    10.20.5.130      00001010.00010100.00000101.10000010
mask       255.255.255.192  11111111.11111111.11111111.11000000
network    10.20.5.128      00001010.00010100.00000101.10000000  (AND)
broadcast  10.20.5.191      00001010.00010100.00000101.10111111  (host bits all 1)
hosts      10.20.5.129 to 10.20.5.190  (62 usable)
```

Set all host bits to 0 and you have the **network address**. Set them all to 1 and you have the **broadcast address**, which reaches everyone on that network. Neither can be given to a machine, so a network with *h* host bits has `2^h − 2` usable addresses.

### The ten-second method

You rarely need the full binary. Use the **block size**:

1. Find the byte where the mask is neither 255 nor 0. Here it is the last: 192.
2. Block size is `256 − 192 = 64`.
3. Networks start at multiples of 64: 0, 64, 128, 192.
4. 130 falls in the 128–191 block. 120 falls in the 64–127 block.

Different blocks, so different networks. The printer and the laptop will never talk directly, whatever the cable.

Keep this chart where you can see it — it answers most real questions without any binary at all:

| CIDR | Mask | Block size | Usable hosts |
|---|---|---|---|
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /27 | 255.255.255.224 | 32 | 30 |
| /28 | 255.255.255.240 | 16 | 14 |
| /29 | 255.255.255.248 | 8 | 6 |
| /30 | 255.255.255.252 | 4 | 2 |

### How a computer actually uses this

Before sending, a machine ANDs **its own** address and the target address, each with **its own** mask. Same result: the target is a neighbour on the same wire, so look up its MAC address and send directly. Different result: send to the default gateway and let a router deal with it.

Notice the decision uses only your own mask. If two machines are given different masks, one can think they are neighbours while the other does not — and then traffic flows in one direction only. That is one of the nastiest small faults in networking, and you will reproduce it in the lab.

### Addresses with special jobs

| Range | Purpose |
|---|---|
| 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 | private: free for anyone inside, never routed on the internet |
| 100.64.0.0/10 | shared space used by providers behind their own address translation |
| 127.0.0.0/8 | loopback: this machine itself |
| 169.254.0.0/16 | link-local: "I asked for an address and nobody answered" |
| 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24 | for documentation and examples |
| 224.0.0.0/4 | multicast: one sender, many chosen receivers |

If a user reads you an address starting 169.254, you already know the fault before they finish the sentence: the machine never reached a DHCP server.

## Watch it done

Aminata takes the ticket. "Mask ends in 192, blocks of 64. The printer at 130 is in the 128 block. The laptop at 120 is in the 64 block. Two networks on one switch, no router between them." The fix: give the laptop an address from 129 to 190 — "or ask why he chose /26 at all, which is the better question."

Then she shows the trap. "People guess that a *bigger* network must swallow both. Try a /25." With a /25 the block size is 128, so 120 and 130 are *still* in different blocks: 0–127 and 128–255. Only a /24 puts them together here. "Do not guess. Count blocks."

She proves it with the tool she is about to have you build. Running it on the printer address shows the network and broadcast in dotted form and in binary, so there is nothing to take on trust:

```console
$ python3 cidr.py 10.20.5.130/26
```

And the "same network?" question the ticket actually asks — the printer's view of the laptop:

```console
$ python3 cidr.py 10.20.5.130/26 10.20.5.120
```

There is the ticket, answered in the one place it is decided: the block.

## Lab

### Part A. By hand first (pen only)

1. For each of these, give the network, broadcast, first and last host, and number of hosts: `192.168.1.77/27`, `10.20.63.200/20`, `172.16.5.9/30`, `10.20.5.130/25`. For the `/20` the interesting byte is the **third** (block size `256 − 240 = 16` in the third byte). Write your answers down before you build anything — the point is to beat the computer, then check it.

### Part B. Build the calculator

2. Type the calculator yourself — typing it is how the bit operations stick. It converts to and from the single 32-bit integer, builds the mask, ANDs for the network, ORs the host bits for the broadcast, and (if you pass a second address) answers the neighbour question using the first machine's mask.

Save this as `cidr.py`:

```python
# file: cidr.py
"""A subnet calculator written from the bits up.
Usage: python3 cidr.py 10.20.5.130/26 [other-address]"""
import sys

def to_int(a):
    parts = [int(x) for x in a.split(".")]
    if len(parts) != 4 or not all(0 <= p <= 255 for p in parts):
        raise ValueError(f"bad address {a}")
    return parts[0] << 24 | parts[1] << 16 | parts[2] << 8 | parts[3]

def to_text(n):
    return ".".join(str(n >> s & 255) for s in (24, 16, 8, 0))

def to_bits(n):
    b = f"{n:032b}"
    return ".".join(b[i:i+8] for i in (0, 8, 16, 24))

def subnet(cidr):
    addr, bits = cidr.split("/"); bits = int(bits); n = to_int(addr)
    mask = (0xFFFFFFFF << (32 - bits)) & 0xFFFFFFFF     # `bits` ones, then zeros
    net = n & mask                                      # AND keeps the network part
    last = n | (~mask & 0xFFFFFFFF)                     # OR fills the host part with ones
    usable = (last - net + 1) if bits >= 31 else (last - net - 1)
    return dict(address=n, mask=mask, network=net, broadcast=last, usable=usable, bits=bits)

if __name__ == "__main__":
    s = subnet(sys.argv[1])
    for k in ("address", "mask", "network", "broadcast"):
        print(f"{k:10} {to_text(s[k]):16} {to_bits(s[k])}")
    if s["bits"] >= 31:
        lo, hi = s["network"], s["broadcast"]
    else:
        lo, hi = s["network"] + 1, s["broadcast"] - 1
    print(f"{'hosts':10} {to_text(lo)} to {to_text(hi)}  ({s['usable']} usable)")
    if len(sys.argv) > 2:                               # neighbour test uses the FIRST machine's mask
        other = to_int(sys.argv[2])
        same = (other & s["mask"]) == s["network"]
        verdict = "on this network -> send directly" if same else "NOT on this network (different block) -> send via gateway"
        print(f"{sys.argv[2]} is {verdict}")
```

3. Check it against your hand answers from Part A:

```console
$ python3 cidr.py 192.168.1.77/27
address    192.168.1.77     11000000.10101000.00000001.01001101
mask       255.255.255.224  11111111.11111111.11111111.11100000
network    192.168.1.64     11000000.10101000.00000001.01000000
broadcast  192.168.1.95     11000000.10101000.00000001.01011111
hosts      192.168.1.65 to 192.168.1.94  (30 usable)
$ python3 cidr.py 10.20.63.200/20
address    10.20.63.200     00001010.00010100.00111111.11001000
mask       255.255.240.0    11111111.11111111.11110000.00000000
network    10.20.48.0       00001010.00010100.00110000.00000000
broadcast  10.20.63.255     00001010.00010100.00111111.11111111
hosts      10.20.48.1 to 10.20.63.254  (4094 usable)
```

Did your pen agree? The `/20` is the one people get wrong, because the boundary is in the third byte.

### Part C. Test it against a judge that cannot be argued with

4. Never trust a calculator you wrote on a Tuesday. Python ships a trusted address library; compare a thousand random cases against it.

Save this as `test_cidr.py`:

```python
# file: test_cidr.py
"""Check cidr.py against the standard library on 1000 random addresses."""
import ipaddress, random
from cidr import subnet
random.seed(7)
for _ in range(1000):
    a = f"{ipaddress.ip_address(random.getrandbits(32))}/{random.randint(1, 32)}"
    mine = subnet(a)
    ref = ipaddress.ip_interface(a).network
    assert (mine["network"], mine["broadcast"]) == (int(ref[0]), int(ref[-1])), a
print("1000 random addresses agree with the standard library")
```

```console
$ python3 test_cidr.py
1000 random addresses agree with the standard library
```

This habit — checking your tool against a second, independent source — is worth more than the tool. **Try it yourself:** break the calculator on purpose. Change the mask line to `<< (31 - bits)` and re-run `test_cidr.py`. It should fail on the very first case and print the address that broke it. Then change it back and confirm the thousand pass again. A test that never fails is proving nothing.

### Part D. Reproduce the one-way fault

5. Machine A is `10.20.1.10/24`. Machine B is `10.20.1.200/25`. Use the tool to see what each believes about the other:

```console
$ python3 cidr.py 10.20.1.10/24 10.20.1.200
address    10.20.1.10       00001010.00010100.00000001.00001010
mask       255.255.255.0    11111111.11111111.11111111.00000000
network    10.20.1.0        00001010.00010100.00000001.00000000
broadcast  10.20.1.255      00001010.00010100.00000001.11111111
hosts      10.20.1.1 to 10.20.1.254  (254 usable)
10.20.1.200 is on this network -> send directly
$ python3 cidr.py 10.20.1.200/25 10.20.1.10
address    10.20.1.200      00001010.00010100.00000001.11001000
mask       255.255.255.128  11111111.11111111.11111111.10000000
network    10.20.1.128      00001010.00010100.00000001.10000000
broadcast  10.20.1.255      00001010.00010100.00000001.11111111
hosts      10.20.1.129 to 10.20.1.254  (126 usable)
10.20.1.10 is NOT on this network (different block) -> send via gateway
```

A thinks B is a neighbour and sends directly; B thinks A is a stranger and sends to a gateway that may not carry the reply. The user reports "it half works" — pings out but not back, or a connection that opens and then stalls. The cause is two different masks, and only the tool (or the binary) shows it.

6. **Write the wall chart**: one page with the block sizes for /24 to /30, the usable-host count for each, and the ticket above worked out as the example. Pin it above the bench; you will use it more than any command.

## Common mistakes

- Giving a machine the network or broadcast address. `10.20.5.128/26` is a network, not a host; `10.20.5.191/26` is its broadcast.
- Thinking addresses that look alike are close. `10.20.5.127` and `10.20.5.128` are neighbours as numbers and strangers in a /25.
- Assuming /24 because the address starts with 192.168. The old address classes disappeared in 1993. The mask is always stated, never guessed.
- Copying the mask but forgetting the gateway when you move a machine — a classic cause of "it was working yesterday".
- Reading the wrong byte. In `10.20.63.200/20` the boundary is in the third byte, not the fourth.

## Go deeper

**A /31 has no room for a network and a broadcast address, yet it is used constantly.** On a cable with exactly two ends there is nobody to broadcast to, so RFC 3021 allows both addresses to be used as hosts. This halves the address cost of the thousands of point-to-point links between routers. Your calculator already handles it — see the `bits >= 31` branch. A /32 names a single machine and is everywhere on routers and in the cloud.

**IPv6** uses 128 bits, written in hexadecimal, such as `2001:db8:20:5::130`. The same AND logic applies, but the habits change: almost every local network is a /64, which holds more addresses than you could ever assign, so you stop counting hosts and plan only the network part. There is no broadcast. A link-local address starting `fe80::` is present on every interface always — that is normal, not a fault the way 169.254 is in IPv4.

**Think it through:** a /64 holds about 18 billion billion addresses. Why not use a /120 and "save" some? *(Automatic address configuration in IPv6 relies on the last 64 bits being free. The "saving" buys nothing, because every site is handed thousands of /64s — the scarce thing is network numbers, not host numbers.)*

## Check yourself

1. Is `10.20.7.255/22` a valid host address?
2. How many usable hosts has a /29?
3. What is the smallest mask that puts `10.20.4.9` and `10.20.7.200` on one network?
4. Two machines on one switch: `10.0.0.5/24` and `10.0.0.6/30`. Can 10.0.0.5 reach 10.0.0.6 directly, and can 10.0.0.6 reach 10.0.0.5 directly? Explain the asymmetry.
5. A user reads you `169.254.18.40`. What happened, and what do you check first?

**Answers.**
1. No. A /22 covers `10.20.4.0` to `10.20.7.255`, so `.7.255` is the **broadcast** address of that block — not usable.
2. Six. A /29 has 3 host bits, `2^3 − 2 = 6`.
3. /22. It spans `10.20.4.0`–`10.20.7.255`, which contains both; a /23 (`10.20.4.0`–`10.20.5.255`) does not reach `.7.200`.
4. 10.0.0.5 (/24) ANDs both to `10.0.0.0` → treats .6 as a neighbour → sends directly. 10.0.0.6 (/30) has network `10.0.0.4`–`10.0.0.7`; .5 is inside it too, so here *both* think they are neighbours — this pair actually works. Change .5 to .200 and the /30 machine would reject it: that is where the one-way fault bites. The lesson: the answer depends entirely on each machine's own mask.
5. The machine asked for an address by DHCP and nobody answered, so it self-assigned a link-local address. Check the DHCP server, the cable/link to it, and the VLAN before anything else — the machine's own IP stack is fine.

## Your variation

Extend `cidr.py` to IPv6 using Python integers. Only the parsing (`to_int`, `to_text` → 128-bit, hex groups) and the widths change; the AND and OR are the same two lines. Cross-check it against `ipaddress.ip_interface` exactly as in Part C — the habit transfers unchanged.

## Workplace note

Interviewers ask subnet questions because the answer shows whether you understood or memorised. Explain the block method aloud while you work: "mask 192, block 64, so .130 is in the .128 network". They are listening to how you think, not waiting for the number. And in real work, the engineer who checks their subnet tool against the standard library is the one whose addressing plan does not collapse in month three.
