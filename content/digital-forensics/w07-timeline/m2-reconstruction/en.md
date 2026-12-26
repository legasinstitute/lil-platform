---
id: m2-reconstruction
lang: en
title: "Reconstructing an incident across all sources"
minutes: 150
outcomes:
  - "Combine all evidence sources."
  - "Reconstruct the full incident."
  - "Reason about the complete picture."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Assemble the whole picture

Real incidents are understood by combining everything — disk, memory, network, logs — into one coherent account. Learn to reconstruct a full incident across all sources, letting each corroborate and complete the others, into a single defensible narrative of what happened.

## Concept

Each evidence source shows part of an incident: **disk** (files, persistence), **memory** (what was running), **network** (communication, exfiltration), **logs** (actions, access). Full **incident reconstruction** combines them into one coherent account on a shared timeline, where each source **corroborates** the others (the login in the log matches the connection in the pcap matches the process in memory) and **fills gaps** the others leave. The result is a defensible narrative: how the attacker got in, what they did, how they persisted, what they took. You reason about the **complete picture** — and are honest where sources conflict or gaps remain. This multi-source reconstruction is the essence of DFIR: no single source tells the whole story.

## Watch it done

Fatmata combines everything on one timeline: the network showed the entry and exfiltration, memory showed the running malware, logs showed the actions, disk showed the persistence — each corroborating the others into one clear account. 'No single source told the story,' she says. 'Together, on one timeline, they do. That's incident reconstruction.'

## Lab

1. Combine disk, memory, network and log evidence from a scenario onto one timeline.
2. Reconstruct the full incident, letting sources corroborate and complete each other.
3. Produce a single coherent narrative (entry, actions, persistence, impact); note conflicts/gaps.
4. Commit the full reconstruction.

## Your variation

Point to one place where one source filled a gap another left, and one where two sources corroborated — showing why you need them all.

## Workplace note

Reconstructing a full incident across all sources — corroborating, filling gaps, into one defensible narrative — is the essence of DFIR. It's what produces a complete, trustworthy account of an attack, which no single source can give.
