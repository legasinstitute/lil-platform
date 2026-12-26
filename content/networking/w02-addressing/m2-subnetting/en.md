---
id: m2-subnetting
lang: en
title: "Subnetting and VLSM: carve a network"
minutes: 150
outcomes:
  - "Subnet a network into required sizes."
  - "Apply VLSM efficiently."
  - "Avoid overlaps and waste."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Carve an address space to fit

Design is where subnetting earns its keep. Take an address block and carve it into subnets that fit KFL's real needs (different-sized departments) using variable-length masks — with no overlaps and minimal waste.

## Concept

**Subnetting** divides a network into smaller ones; **VLSM** (variable-length subnet masking) lets each subnet be exactly the size it needs instead of all equal — essential for using address space efficiently. The method: list the required subnets and their host counts, sort largest first, and allocate each the smallest block that fits, from the available space, advancing so blocks don't overlap. The results must be correct (every subnet fits, nothing overlaps, waste is minimal) because addressing mistakes cause outages that are miserable to debug. This is a core design skill tested in every networking role.

## Watch it done

Aminata has 192.168.0.0/24 and four departments needing 100, 50, 25 and 10 hosts. She sorts largest-first and allocates /25, /26, /27, /28 in order, each fitting exactly, no overlaps, documenting each network/range/broadcast. 'Largest first, smallest block that fits,' she says. 'That's VLSM — efficient and correct.'

## Lab

1. Take an address block and a set of required subnet sizes (KFL departments).
2. Apply VLSM: allocate largest-first, smallest block that fits, no overlaps.
3. Document each subnet's network address, usable range and broadcast.
4. Verify no overlaps and minimal waste; commit the addressing plan.

## Your variation

Add a growth note: which subnets have room to grow and what you'd do if a department doubled.

## Workplace note

Correct, efficient subnetting is a daily networking skill and a classic interview test. Getting it right prevents outages; getting it wrong causes address conflicts that are painful to track down.
