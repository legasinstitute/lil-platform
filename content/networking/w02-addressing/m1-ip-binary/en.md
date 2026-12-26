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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Same network or not?

A technician set a printer to 10.20.5.130 with mask 255.255.255.192 and a laptop to 10.20.5.120 with the same mask. They are on the same switch and cannot talk. He has replaced the cable twice.

It is not the cable. I need you to see why in ten seconds, by hand, and to write the tool that shows the others.

## Concept

### An address is one number

An IPv4 address is 32 bits. We write it as four numbers from 0 to 255 only because 32 ones and zeros are hard to read. Each of the four is one byte, with these place values:

| 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

That row is 128 + 2 = 130. To go the other way, subtract the largest place value that fits, write a 1, and repeat. Practise until 192 is `11000000`, 224 is `11100000` and 240 is `11110000` without thinking.

### The mask splits the number in two

The first part of an address names the **network** and the rest names the **host** on it. The mask says where the split is: ones cover the network part, zeros the host part. `255.255.255.192` is 26 ones followed by 6 zeros, which we write as `/26`. This is CIDR notation.

The computer finds the network by a bitwise **AND**: the result is 1 only where both bits are 1. Everything under the ones survives and everything under the zeros becomes 0.

```text
address    10.20.5.130      00001010.00010100.00000101.10000010
mask       255.255.255.192  11111111.11111111.11111111.11000000
network    10.20.5.128      00001010.00010100.00000101.10000000
broadcast  10.20.5.191      00001010.00010100.00000101.10111111
hosts      10.20.5.129 to 10.20.5.190  (62 usable)
```

Set all host bits to 0 and you have the **network address**. Set them all to 1 and you have the **broadcast address**, which reaches everyone on that network. Neither can be given to a machine, so a network with *h* host bits has 2^h - 2 usable addresses.

### The ten-second method

You rarely need the full binary. Use the **block size**:

1. Find the byte where the mask is neither 255 nor 0. Here it is the last: 192.
2. Block size is 256 - 192 = **64**.
3. Networks start at multiples of 64: 0, 64, 128, 192.
4. 130 falls in 128 to 191. 120 falls in 64 to 127.

Different blocks, so different networks. The printer and laptop will never talk directly.

### How a computer uses this

Before sending, a machine ANDs its own address and the target with **its own** mask. Same result: the target is a neighbour, so find its MAC address and send directly. Different result: send to the default gateway. Notice that the decision uses only your own mask. If two machines have different masks, one may think they are neighbours while the other does not, and traffic works in one direction only. That is one of the nastiest small faults in networking.

### Addresses with special jobs

| Range | Purpose |
|---|---|
| 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 | private: free for anyone inside, never routed on the internet |
| 100.64.0.0/10 | shared space used by providers behind their own address translation |
| 127.0.0.0/8 | loopback: this machine itself |
| 169.254.0.0/16 | link-local: "I asked for an address and nobody answered" |
| 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24 | for documentation and examples |
| 224.0.0.0/4 | multicast: one sender, many chosen receivers |

If a user reads you an address starting 169.254, you already know the fault: the machine never reached a DHCP server.

## Watch it done

Aminata takes the ticket. "Mask ends in 192, blocks of 64. The printer at 130 lives in the 128 block. The laptop at 120 lives in the 64 block. Two networks on one switch with no router between them." She writes the fix: give the laptop an address from 129 to 190. "Or ask why he chose /26 at all, which is the better question."

Then she shows the trap. With a /25 the block size is 128, and both 120 and 130 are *still* in different blocks: 0 to 127 and 128 to 255. "People guess that a bigger network must include both. Only /24 does here. Do not guess. Count blocks."

## Lab

**1. By hand first.** On paper, for each of these give the network, broadcast, first and last host, and number of hosts: `192.168.1.77/27`, `10.20.63.200/20`, `172.16.5.9/30`, `10.20.5.130/25`. For the /20 the interesting byte is the third.

**2. Build the calculator** and check your answers. Type the `subnet` function yourself.

Save this as `cidr.py`:

```python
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
```

**3. Test it against an independent judge.** Python has a trusted library for this. Compare a thousand random cases:

```python
# file: test_cidr.py
import ipaddress, random
from cidr import subnet
random.seed(7)
for _ in range(1000):
    a = f"{ipaddress.ip_address(random.getrandbits(32))}/{random.randint(1, 32)}"
    mine, ref = subnet(a), ipaddress.ip_interface(a).network
    assert (mine["network"], mine["broadcast"]) == (int(ref[0]), int(ref[-1])), a
print("1000 random addresses agree with the standard library")
```

This habit, checking your tool against a second source, is worth more than the tool.

**4. Add a same-network test**: `python3 cidr.py 10.20.5.130/26 10.20.5.120` should answer whether the first machine would treat the second as a neighbour. Remember whose mask decides.

**5. Reproduce the one-way fault on paper.** Machine A is 10.20.1.10/24. Machine B is 10.20.1.200/25. Say what each does when it sends to the other. Then say what the user would report.

**6. Write the wall chart**: one page with the block sizes for /24 to /30, number of hosts, and the ticket above worked out as the example.

## Common mistakes

- Giving a machine the network or broadcast address. `10.20.5.128/26` is not a host.
- Thinking that addresses that look alike are close. 10.20.5.127 and 10.20.5.128 are neighbours as numbers and strangers in a /25.
- Assuming /24 because the address starts with 192.168. The old address classes disappeared in 1993. The mask is always stated, never guessed.
- Copying the mask but not the gateway when moving a machine.

## Go deeper

**A /31 has no room for a network and a broadcast address, yet it is used all the time.** On a cable with exactly two ends there is nobody to broadcast to, so RFC 3021 allows both addresses to be used. This halves the cost of links between routers. Your calculator handles it: look for the test on `bits >= 31`. A /32 names one single machine and is common on routers and in the cloud.

**IPv6** uses 128 bits, written in hexadecimal, such as `2001:db8:20:5::130`. The same AND logic applies, but the habits change: almost every local network is a /64, which has more addresses than you could ever use, so you stop counting hosts and plan only the network part. There is no broadcast. A link-local address starting `fe80::` is always present on every interface, and that is normal, not a fault as 169.254 is in IPv4.

**Think it through:** a /64 holds 18 billion billion addresses. Why not use a /120 and "save" some? (Automatic addressing in IPv6 relies on the last 64 bits. The saving has no value, because every site receives thousands of /64s.)

## Check yourself

1. Is 10.20.7.255/22 a valid host address?
2. How many usable hosts has a /29?
3. What mask puts 10.20.4.9 and 10.20.7.200 on one network, as small as possible?

**Answers.** 1: no. The block covers 10.20.4.0 to 10.20.7.255, so it is the broadcast address. 2: six. 3: /22.

## Your variation

Extend the calculator to IPv6 with Python integers. Only the parsing and printing change. The AND is the same line.

## Workplace note

Interviewers ask subnet questions because the answer shows whether you understand or memorised. Explain the block method aloud while you work. They are listening to how you think.
