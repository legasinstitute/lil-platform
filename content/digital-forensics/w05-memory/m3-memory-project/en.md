---
id: m3-memory-project
lang: en
title: "Project: investigate a compromised system's memory"
minutes: 150
outcomes:
  - "Investigate a memory image fully."
  - "Determine what happened in memory."
  - "Report findings with evidence."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Find the compromise in the memory

Investigate the memory image of a simulated compromised KFL system: determine what was running, what it was doing, and what the evidence shows about the compromise — reporting findings tied to the memory evidence, the way a DFIR analyst investigates a live compromise.

## Concept

This integrates the week into a memory investigation. On a practice image of a compromised system, you work Volatility to answer: what was **running** (any malicious or masquerading processes?), what was it **doing** (connections, injected code, command history?), and what does it reveal about the **compromise** (initial access, actions, persistence)? You report findings **tied to the memory evidence**, with appropriate confidence and noting what memory alone can and can't tell you (it's a snapshot — it shows the moment of capture, not necessarily the full history). This memory-based investigation is a core DFIR capability, often the fastest way to understand a live compromise and the only way to catch memory-resident threats.

## Watch it done

Fatmata investigates the image: a masquerading process, its connection to a command-and-control address, and the commands it ran — all from memory. She reports the compromise, tied to the evidence, noting that memory is a snapshot so some history must come from logs/disk. 'Memory showed me the live compromise in minutes,' she says. 'Then I'd corroborate with the other sources.'

## Lab

1. Investigate a practice memory image of a compromised system (processes, connections, activity).
2. Determine what the evidence shows about the compromise (access, actions, persistence).
3. Report findings tied to the memory evidence, with confidence and the limits of memory evidence.
4. Commit the investigation report.

## Your variation

Note where you'd corroborate the memory findings with disk and log evidence — pointing toward the capstone's multi-source approach.

## Workplace note

A memory-based investigation of a compromise — findings tied to evidence, aware of memory's limits — is a core, high-value DFIR capability. It's often the fastest route to understanding a live attack and the only way to catch memory-resident threats.
