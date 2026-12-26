---
id: m2-virtual-networks
lang: en
title: "Build a virtual network with Linux namespaces"
minutes: 180
outcomes:
  - "Create network namespaces."
  - "Connect them with virtual links."
  - "Test connectivity you built."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Build a real network in software

You don't need hardware to build networks. Use Linux network namespaces and virtual Ethernet to build a working multi-host network entirely in software on one machine — create 'hosts', connect them, address them, and prove they can talk.

## Concept

Linux **network namespaces** give each a separate network stack — effectively a virtual host — and **veth pairs** (virtual Ethernet cables) and a software **bridge** (virtual switch) connect them. With these you build a real network on a single machine: create namespaces as hosts, wire them to a bridge, assign IPs, and ping between them — everything you learned, made tangible and free. This is how modern container networking actually works under the hood, so it's not a toy: it's the real mechanism, and a superb way to learn and experiment without any hardware.

## Watch it done

Aminata creates two namespaces, connects each to a software bridge with veth pairs, assigns them IPs in the same subnet, and pings between them — a working two-host LAN on one laptop. She captures the ARP and ICMP on the bridge. 'No hardware, a real network,' she says. 'And this is literally how containers get networked.'

## Lab

1. Create two or more network namespaces (virtual hosts) on one machine.
2. Connect them with veth pairs and a software bridge; assign IPs in a subnet.
3. Prove connectivity (ping) and capture the traffic on the bridge.
4. Commit a script that builds the network and a note on how it maps to real switching.

## Your variation

Add a third host and show the bridge behaving like a switch (frames reaching the right host) — L2 in action.

## Workplace note

Building real networks in software with namespaces is a powerful, free way to learn, experiment and test — and it's the actual mechanism behind container networking, so it's directly relevant to modern infrastructure work.
