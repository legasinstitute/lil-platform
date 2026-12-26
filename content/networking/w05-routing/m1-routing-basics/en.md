---
id: m1-routing-basics
lang: en
title: "How routing works: packets between networks"
minutes: 120
outcomes:
  - "Explain routing and routing tables."
  - "Trace a packet across networks."
  - "Read and reason about routes."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Understand how packets cross networks

Routing is how a packet gets from one network to another, hop by hop. Learn what a routing table is, how a router chooses the next hop, and trace a packet's journey across several networks — the core idea that makes the internet an inter-network.

## Concept

A **router** connects networks and forwards packets between them based on their destination IP. Each device has a **routing table**: a list of destinations (networks) and the **next hop** (or interface) to reach each, plus a **default route** for everything else. Forwarding is per-hop: each router looks up the destination, sends the packet to the next hop, which repeats — no single device knows the whole path. **Longest-prefix match** picks the most specific matching route. Understanding routing tables and next-hop forwarding is the heart of how the internet works as a network of networks.

## Watch it done

Aminata reads a host's routing table: a route for the local subnet (direct), and a default route to the gateway for everything else. She traces a packet to a far network: host to gateway, gateway to next router, hop by hop, each consulting its own table. 'No one knows the whole path,' she says. 'Each hop just knows the next step. That's routing.'

## Lab

1. Read and explain a real routing table (local routes, default route, next hops).
2. Explain next-hop forwarding and longest-prefix match.
3. Trace a packet's journey across several networks, hop by hop.
4. Commit the explainer with a routing table and a traced example.

## Your variation

Add what happens when there's no matching route and no default — and why a wrong default route breaks everything.

## Workplace note

Understanding routing tables and next-hop forwarding is essential to designing, operating and troubleshooting any network beyond a single LAN. It's the concept that scales a network to the whole internet.
