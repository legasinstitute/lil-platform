---
id: m1b-first-tools
lang: en
title: "First tools: ping, traceroute, and reading a path"
minutes: 90
outcomes:
  - "Use ping and traceroute."
  - "Interpret latency and hops."
  - "Diagnose a basic reachability problem."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** See the network with real commands

Use the everyday diagnostic tools for real: ping and traceroute from a Linux machine, to measure reachability and latency and map the actual path packets take to a destination — then interpret what the output means.

## Concept

Two tools answer most first questions. **ping** sends ICMP echoes to test reachability and measure round-trip latency (and loss). **traceroute** reveals the **path** — each router (hop) between you and a destination, with the latency to each — by cleverly using expiring packets. Reading them is a skill: high latency at one hop vs all hops means different things; loss at the final hop vs a middle hop points to different causes. These are the first tools you reach for in any network problem, so you learn to read them precisely, not just run them.

## Watch it done

Aminata pings a server (low, steady latency — healthy) then traceroutes it, reading the hops: latency climbs gradually (normal) until one hop spikes and the rest follow — a bottleneck there. She shows a dead destination: ping times out, traceroute stops at the last reachable hop. 'The output tells a story,' she says. 'Learn to read it.'

## Lab

1. Use ping to test reachability and measure latency/loss to several destinations.
2. Use traceroute to map the path and read the per-hop latencies.
3. Interpret the results: what's healthy, what points to a problem and where.
4. Commit a short report of your findings with the raw output.

## Your variation

Traceroute to a destination in another country and in your own, and explain the latency difference by the path and distance.

## Workplace note

Reading ping and traceroute precisely is the foundation of network troubleshooting. An engineer who interprets them correctly localises problems fast; one who only runs them stays stuck.
