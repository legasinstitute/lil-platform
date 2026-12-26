---
id: m3-routing-project
lang: en
title: "Project: build KFL's routed network (virtual)"
minutes: 180
outcomes:
  - "Build a realistic routed topology."
  - "Apply the addressing scheme."
  - "Verify, document and diagram it."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Build KFL's network for real (in software)

Bring addressing (W2) and routing together: build KFL's multi-site routed network virtually, using your addressing scheme, with routers between sites/departments, full reachability where intended, and a clear diagram and documentation — a real network you built and can prove works.

## Concept

This integrates the course so far: your **addressing scheme** (W2) realised as real subnets (namespaces), connected by **routers** (W5) into a topology resembling KFL's sites and departments, with routing configured for correct reachability and the **segmentation** boundaries (W4) respected. You verify it thoroughly (reachability where intended, isolation where required), **diagram** it clearly, and document how it's built so someone else could reproduce or extend it. This is a genuine (virtual) network build — the kind of artifact that demonstrates you can take a design all the way to a working, tested, documented network.

## Watch it done

Aminata builds KFL's network: subnets per department from her addressing plan, routers between them, segmentation respected, full reachability tested where intended. She diagrams it and writes the build-and-verify doc. 'Design, build, test, document,' she says. 'That's a network engineer's whole job, and now you've done it end to end.'

## Lab

1. Build KFL's multi-site routed network virtually using your W2 addressing scheme.
2. Configure routing for correct reachability; respect segmentation boundaries.
3. Verify thoroughly (reachability where intended, isolation where required).
4. Diagram and document the build so it's reproducible; commit everything.

## Your variation

Add a 'failure test': take down one router and show what loses connectivity — a first look at redundancy and resilience.

## Workplace note

A complete, working, tested, documented network build — from an addressing design to a verified routed topology — is exactly what demonstrates network-engineering competence. It's design, implementation and verification in one artifact.
