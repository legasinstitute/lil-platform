---
id: m3-path-project
lang: en
title: "Project: map and document a real network path"
minutes: 150
outcomes:
  - "Investigate a real path end to end."
  - "Combine tools into a diagnosis."
  - "Document for others."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Document how traffic really flows

Investigate and document how traffic actually flows from a machine to a service: the local setup (IP, gateway, DNS), the path across the internet, and where latency comes from — a real, documented network investigation KFL could use.

## Concept

This puts the week together into a real investigation. You document the **local** picture (your IP/subnet, default gateway, DNS servers — with the commands that reveal them), then the **path** to a chosen service (traceroute, latency per hop), then a **diagnosis** of where time goes and whether anything looks wrong. The deliverable is clear enough that a colleague could understand the route and spot a problem — the kind of documented investigation real network engineers produce when someone says 'the connection is slow'.

## Watch it done

Aminata documents a path end to end: local IP/gateway/DNS from `ip` and `resolvectl`, then the traceroute to the service with latencies, then her read — most latency is the long-distance hops, local network is fine, one hop shows minor loss worth watching. Clear enough for anyone to follow. 'That's an investigation, not just commands,' she says.

## Lab

1. Document the local network picture (IP/subnet, gateway, DNS) with the commands that show each.
2. Map the path to a chosen service with traceroute and per-hop latency.
3. Diagnose where latency comes from and whether anything looks wrong.
4. Write it up clearly for a colleague; commit the investigation.

## Your variation

Compare the path to two different services and note where they diverge and converge — a glimpse of internet routing.

## Workplace note

A clear, documented network investigation is exactly what's needed when someone reports a vague 'it's slow'. Being able to turn tools into an understandable diagnosis is what makes a network engineer useful.
