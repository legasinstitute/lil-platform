---
id: m3-network-project
lang: en
title: "Project: investigate the network side of an incident"
minutes: 150
outcomes:
  - "Investigate a capture end to end."
  - "Build the network account of an incident."
  - "Report with evidence and corroboration."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Produce the network investigation

Investigate the network capture from a simulated KFL incident end to end: identify what happened on the network, build the account (how the attacker communicated and what was taken), corroborate with other evidence, and report it with the traffic evidence for each conclusion — the network investigation a DFIR analyst delivers.

## Concept

This integrates the week into a complete network investigation. Given the capture from a scenario, you analyse it (W6.1), identify IOCs and reconstruct the network activity (W6.2), and build the **network account** of the incident: how the attacker made contact, how they controlled the compromise, what data moved and where. You **corroborate** with the disk/memory/log evidence available and **report** the account with the specific traffic evidence for each conclusion, appropriate confidence, and noting what the network evidence does and doesn't show (e.g. encrypted traffic you can see but not read). This network investigation, combined with the host investigations, is what fully explains an incident — directly preparing for the capstone's multi-source investigation.

## Watch it done

Fatmata delivers the network investigation: the attacker's entry connection, the C2 channel, the exfiltrated data and its destination — each tied to the traffic, corroborated with the memory and log findings, and honest that one channel was encrypted so its contents are unknown. 'Here's what happened on the network, backed by the packets,' she says. 'Join it with the host side and the incident is fully explained.'

## Lab

1. Investigate a practice incident capture end to end; identify what happened on the network.
2. Build the network account (contact, control, data movement) with traffic evidence for each step.
3. Corroborate with other evidence; state confidence and what the network can't show.
4. Commit the network investigation report.

## Your variation

Add a note on what encryption hid from you and how you'd still reason about encrypted traffic (volume, timing, endpoints).

## Workplace note

A complete network investigation — an evidence-backed account of how an attack communicated and what left, corroborated and honest about limits — is a core DFIR deliverable. Combined with host forensics, it's what fully explains an incident.
