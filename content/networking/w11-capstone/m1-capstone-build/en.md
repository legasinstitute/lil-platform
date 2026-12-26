---
id: m1-capstone-build
lang: en
title: "Capstone part 1: build KFL's complete network"
minutes: 240
outcomes:
  - "Design and build a complete network."
  - "Address, route, secure and serve it."
  - "Verify, monitor and document it."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Build the whole network, to standard

Design and build KFL's complete network (virtually): a full addressing scheme, a routed multi-site topology, segmented security zones with firewalls, core services (DNS/DHCP), secure remote access (VPN), and monitoring — everything from the course, assembled into one working, secured, documented network.

## Concept

The capstone is the whole discipline in one network. You deliver: an **addressing scheme** (W2) realised as subnets; a **routed topology** connecting sites/departments (W5); **segmented security zones** with default-deny firewalls enforcing least-privilege inter-zone policy (W4, W7); **core services** — DNS and DHCP serving the network (W6); **secure remote access** via WireGuard respecting segmentation (W8); and **monitoring** with a baseline and alerts (W9). You verify it thoroughly (reachability where intended, isolation where required, services working, security holding), **diagram and document** it so another engineer could run it, and ideally include a **cloud design** (W10) for one service. This is a genuine, complete, secured, operable network build.

## Watch it done

Aminata builds KFL's whole network virtually: addressing, routing across departments, zones and firewalls, DNS/DHCP, WireGuard remote access, monitoring with alerts — all verified and diagrammed, with an operations doc. 'Design, build, secure, serve, monitor, document,' she says. 'The whole job, in one network. Now defend it.'

## Lab

1. Design and build KFL's complete network virtually: addressing, routing, segmentation, firewalls, DNS/DHCP, VPN remote access, monitoring.
2. Verify thoroughly: reachability, isolation, services, security, and alerting all work.
3. Diagram and document it so another engineer could operate it.
4. Commit the full build (scripts/configs), diagram and docs.

## Your variation

Add one resilience element (a redundant service or path) and show what it protects against — a step toward production-grade design.

## Workplace note

A complete, working, secured, monitored, documented network — built from an addressing design all the way to operations — is the centrepiece that proves you can do real network engineering end to end, not just individual pieces.
