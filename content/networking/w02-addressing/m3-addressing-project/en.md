---
id: m3-addressing-project
lang: en
title: "Project: a complete addressing scheme for KFL"
minutes: 150
outcomes:
  - "Design a full addressing scheme."
  - "Make it scalable and documented."
  - "Verify and justify it."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Design KFL's whole address plan

Design a complete, documented IP addressing scheme for KFL: multiple sites and departments, room to grow, sensible aggregation, and private addressing done right — the kind of plan a real network is built from.

## Concept

A real addressing scheme is a design document: an overall private address space (RFC 1918), divided per site, then per department/function with VLSM, chosen so subnets can be **aggregated** (summarised) for tidy routing and so there's **room to grow**. You document every subnet (purpose, network, range, gateway, broadcast), justify the structure, and verify correctness. Good addressing is quiet and invisible when right; when wrong it causes conflicts, routing mess and rework. This plan is the blueprint the routing, DNS/DHCP and security weeks build on.

## Watch it done

Aminata designs KFL's scheme: 10.0.0.0/8 private space, /16 per site, VLSM within each site for departments, aggregatable blocks, growth headroom, all documented in a table with purpose and gateway. 'This is the blueprint,' she says. 'Get it right and everything else — routing, DNS, firewalls — falls into place.'

## Lab

1. Design a complete addressing scheme for KFL: private space, per-site and per-department subnets with VLSM.
2. Make it aggregatable and leave room to grow.
3. Document every subnet (purpose, network, range, gateway, broadcast) in a table.
4. Verify correctness and justify the structure; commit the plan.

## Your variation

Add a short note on why you chose private addressing and how NAT will let these hosts reach the internet — linking to later weeks.

## Workplace note

A complete, scalable, documented addressing scheme is the foundation a whole network is built on. The ability to design one that's correct, efficient and future-proof is a mark of a real network engineer.
