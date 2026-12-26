---
id: m3-subnets-and-network-fault-report
lang: en
title: "Subnets and the network fault report (module proof)"
minutes: 240
outcomes:
  - "Calculate network, broadcast and usable hosts for a subnet."
  - "Explain why subnets matter for support."
  - "Write a network fault report."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Lagos is asking about our subnets

The regional network team wants our subnet details and a report on last week's internet outage. Work out the eight subnets in `subnets.txt`, and write the outage report: this is your module proof.

## Concept

An address like **192.168.1.130/26** has a **prefix length** (/26): the first 26 bits are the network, the rest are hosts.

- **Network address**: all host bits 0 (the subnet's name). For /26 the blocks are 0, 64, 128, 192, so 192.168.1.130 is in **192.168.1.128**.
- **Broadcast address**: all host bits 1: 192.168.1.191.
- **Usable hosts**: 2^(host bits) - 2 = 2^6 - 2 = **62** (network and broadcast are not usable). /30 gives 2 (point-to-point links).

| Prefix | Mask | Block size | Usable |
|---|---|---|---|
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | .128 | 128 | 126 |
| /26 | .192 | 64 | 62 |
| /27 | .224 | 32 | 30 |
| /28 | .240 | 16 | 14 |
| /22 | 255.255.252.0 | 4 in the third octet | 1022 |

Support use: is a PC in the right subnet? Is the gateway inside it? Why can 10.20.4.37/22 reach 10.20.6.9 directly?

**Network fault report** sections: Summary, Symptoms, Tests (with outputs), Cause, Fix, Prevention (for example a backup internet link).

**Interactive:** Finding the block. Which network does 192.168.1.130/26 belong to? Four lines of arithmetic.

## Watch it done

Ama works 172.16.5.9/28: block size 16, so the network is 172.16.5.0, broadcast 172.16.5.15, 14 usable. She checks with Python: `ipaddress.ip_interface('172.16.5.9/28').network`.

## Lab: module proof

1. Write `ITS/M5/subnets.csv` (`cidr,network,broadcast,usable_hosts`) for all eight lines of `subnets.txt`. Work by hand, then check with a calculator or Python.
2. Write `ITS/M5/network-report.md` (250+ words) about the case N3 outage with sections: Summary, Symptoms, Tests, Cause, Fix, Prevention.
3. Run `lil-check its-m5-m3`, then submit for tutor review.

## Your variation

What subnet is your home or office network? Work out its network and broadcast addresses from your own IP and mask.

## Check

Answer the questions in this Mission's check.

## Workplace note

Subnetting is asked in almost every networking and support interview, and a clear outage report is how support teams earn trust.
