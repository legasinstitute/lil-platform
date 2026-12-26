---
id: m3-timeline-project
lang: en
title: "Project: a reconstructed incident timeline"
minutes: 150
outcomes:
  - "Produce a complete incident timeline."
  - "Back every event with evidence."
  - "Communicate the sequence clearly."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Deliver the incident's story

Produce a complete, evidence-backed timeline of a simulated KFL incident: every significant event in order, each tied to the evidence that establishes it, across all sources, clearly communicated — the timeline that lets KFL understand exactly what happened and when.

## Concept

This integrates the week into the key DFIR artifact: a **complete incident timeline**. Every significant event (initial access, each attacker action, exfiltration, persistence) appears in order, each **tied to the specific evidence** that establishes it (this log entry, this pcap stream, this memory artifact, this file timestamp), with time handled correctly and confidence stated. It's **clearly communicated** — readable by responders and leadership, not a raw tool dump. A good incident timeline is the single most useful output of an investigation: it tells the organisation exactly what happened and when, which is what they need to respond, remediate, and prevent recurrence. You produce one for the scenario, backed by evidence throughout.

## Watch it done

Fatmata delivers the timeline: entry at a given time (pcap + log), privilege escalation (memory + log), data access and exfiltration (logs + pcap), persistence (disk) — each event timestamped, evidence-cited, and readable. 'This one page tells KFL exactly what happened and when,' she says. 'It's the most useful thing I produce — it's what they act on.'

## Lab

1. Produce a complete timeline of a simulated incident: every significant event in order.
2. Tie each event to the specific evidence that establishes it, across all sources; handle time correctly.
3. Communicate it clearly for responders and leadership; state confidence.
4. Commit the incident timeline.

## Your variation

Add a one-paragraph plain-language summary of the incident above the detailed timeline — for leaders who won't read every line.

## Workplace note

A clear, complete, evidence-backed incident timeline is the single most useful output of a forensic investigation — it's what an organisation acts on. Producing one that's both rigorous and readable is a defining DFIR skill.
