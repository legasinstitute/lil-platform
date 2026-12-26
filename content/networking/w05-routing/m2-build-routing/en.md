---
id: m2-build-routing
lang: en
title: "Build and test a routed multi-subnet network"
minutes: 180
outcomes:
  - "Configure routing between subnets."
  - "Build a multi-router topology."
  - "Verify end-to-end reachability."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Make packets cross subnets you built

Build it for real: using namespaces, create several subnets connected by routers (Linux hosts with forwarding), configure the routes, and prove a packet can travel from a host in one subnet to a host in another — routing you built and can test.

## Concept

A Linux host with IP forwarding enabled and interfaces on two networks *is* a router. You build a topology: multiple subnets (from W4's namespaces), 'router' namespaces bridging them with forwarding on, and **routes configured** so each host knows how to reach the others (directly for local, via a router for remote). Then you **test end to end**: ping across subnets, traceroute to see the hops, and fix the inevitable missing-route problems (the most common routing bug: a host that can't reply because it has no route back). Building and debugging real routing cements the concept far better than theory.

## Watch it done

Aminata builds three subnets joined by two router namespaces, enables forwarding, and adds routes. First the cross-subnet ping fails — the far host has no route back. She adds the return route and it works; traceroute shows the hops she built. 'Half of routing bugs are a missing return route,' she says. 'Now you'll always check for it.'

## Lab

1. Build a multi-subnet topology with router namespaces (forwarding enabled).
2. Configure routes so hosts can reach other subnets (including return routes).
3. Prove end-to-end reachability (ping and traceroute across subnets).
4. Commit the build script, the routing config and a note on a bug you fixed.

## Your variation

Deliberately remove one route and show exactly how it breaks (and how traceroute reveals where) — then restore it.

## Workplace note

Being able to build and troubleshoot real routing — including the classic missing-return-route bug — is a core, practical network-engineering skill. It turns routing from an abstract diagram into something you can construct and fix.
