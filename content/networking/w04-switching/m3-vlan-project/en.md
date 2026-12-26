---
id: m3-vlan-project
lang: en
title: "Project: a segmented virtual network with VLANs"
minutes: 180
outcomes:
  - "Segment a network logically."
  - "Build and test VLAN-style separation."
  - "Document the design."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Segment a network and prove it

Segment a network for KFL: build a virtual network where different departments are isolated into separate segments (VLAN-style) that can't talk unless allowed — then prove the isolation and the permitted paths work.

## Concept

**VLANs** logically segment one physical network into isolated broadcast domains — so Finance and Guests, say, are separated for security and performance even on shared hardware. You can build the equivalent with namespaces and separate bridges/segments: each department isolated by default, with controlled connectivity only where policy allows (a preview of the firewall week). The deliverable proves both halves: the isolation *works* (a host in one segment can't reach another) and the *permitted* paths work. Segmentation is a core security and design practice — it limits what a compromise or a broadcast storm can reach.

## Watch it done

Aminata builds three segments (Finance, Ops, Guest) as isolated virtual networks, confirms a Guest host can't reach Finance, then opens one controlled path (Ops to a shared server) and proves that specific path works while the rest stays blocked. 'Segmentation isolates by default and connects by exception,' she says. 'That's how you contain a breach.'

## Lab

1. Build a virtual network with multiple isolated segments (departments) using namespaces/bridges.
2. Confirm isolation: hosts in different segments can't reach each other by default.
3. Open one controlled, permitted path and prove it works while the rest stays blocked.
4. Document the design and the tests; commit the build script and results.

## Your variation

Add a short rationale: for KFL, which departments must be isolated from which, and why (security and compliance).

## Workplace note

Network segmentation is one of the highest-value security and design practices — it contains breaches and limits blast radius. Being able to design, build and prove segmentation is a sought-after skill.
