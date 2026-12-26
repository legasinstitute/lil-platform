---
id: m1-ip-binary
lang: en
title: "IP addresses, binary and CIDR"
minutes: 120
outcomes:
  - "Convert between decimal and binary."
  - "Read CIDR notation."
  - "Explain network vs host portions."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Understand addresses at the bit level

Subnetting is impossible without seeing addresses as bits. Learn to convert IPv4 addresses to binary, read CIDR notation, and identify the network and host portions of any address — by hand and then checked with tools.

## Concept

An IPv4 address is 32 bits, written as four decimal octets. The **subnet mask** / **CIDR** prefix (e.g. /24) says how many leading bits are the **network** portion; the rest are the **host** portion. To work with networks you must see this in binary: /24 means the first 24 bits identify the network and the last 8 identify hosts within it. From the prefix you can derive the network address, broadcast address, and number of hosts. This bit-level fluency is the foundation of every addressing and subnetting task — tools help, but you must understand what they compute.

## Watch it done

Aminata takes 192.168.10.0/24, writes it in binary, and shows the /24 boundary: network bits fixed, host bits free, giving 254 usable hosts. She changes it to /26 and shows the network split into four smaller blocks. 'Once you see the bits,' she says, 'subnetting stops being memorisation and becomes obvious.'

## Lab

1. Convert several IPv4 addresses between decimal and binary by hand.
2. For given CIDR prefixes, identify the network and host portions.
3. Derive network address, broadcast and host count for each.
4. Check your work with a tool (ipcalc); commit your worked examples.

## Your variation

Show what changes when you move from /24 to /25 to /26, in binary, and how the host count halves each time.

## Workplace note

Bit-level address fluency is the non-negotiable foundation of networking. Engineers who have it design and troubleshoot addressing confidently; those who rely on calculators without understanding make errors they can't see.
