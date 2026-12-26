---
id: m1-timelines
lang: en
title: "Building forensic timelines"
minutes: 150
outcomes:
  - "Build a timeline from evidence."
  - "Combine timestamps from many sources."
  - "Handle time correctly."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Put events in order, correctly

A timeline is the backbone of an investigation — what happened, in what order. Learn to build a forensic timeline by combining timestamps from many sources into one ordered sequence, handling the time pitfalls (zones, skew, tampering) that trip up careless examiners.

## Concept

A **forensic timeline** orders events from across all evidence sources (file timestamps, logs, memory, network) into a single sequence — the spine of understanding an incident. Building one well means **combining timestamps** from different sources into a common frame, which forces you to handle the **time pitfalls**: **time zones** (normalise to one, usually UTC), **clock skew** (systems' clocks differ), **timestamp types** (created/modified/accessed mean different things), and **tampering** (timestamps can be altered, so corroborate). A **super-timeline** (tools like Plaso/log2timeline) aggregates many sources automatically. A correct timeline turns scattered evidence into a clear sequence; a careless one (mixed time zones, trusted-but-wrong timestamps) produces a confidently wrong story.

## Watch it done

Fatmata builds a timeline from file timestamps, logs and network events — all normalised to UTC, accounting for one system's clock skew. The result is a clean ordered sequence. She flags a timestamp that conflicts with corroborating evidence as possibly tampered. 'The timeline is the spine of the whole investigation,' she says. 'Get the time handling wrong and the whole story is wrong.'

## Lab

1. Build a forensic timeline combining timestamps from several evidence sources.
2. Normalise time (one zone, usually UTC) and account for clock skew and timestamp types.
3. Flag any timestamp that conflicts with corroborating evidence (possible tampering).
4. Commit the timeline and a note on the time handling.

## Your variation

Explain the difference between created/modified/accessed timestamps and why conflating them produces wrong conclusions.

## Workplace note

A correctly-built forensic timeline is the backbone of an investigation — it orders what happened across all evidence. Handling time correctly (zones, skew, tampering) is what separates a clear, true sequence from a confidently wrong one.
