---
id: m3-log-project
lang: en
title: "Project: reconstruct an incident from logs"
minutes: 150
outcomes:
  - "Reconstruct an incident from log evidence."
  - "Correlate across sources."
  - "Report the sequence with evidence."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Reconstruct an incident from the logs

Given the logs from a simulated KFL incident, reconstruct what happened: find the relevant events, correlate across logs to build the sequence, interpret each step, and report the incident timeline with the log evidence for each conclusion — the way a DFIR analyst explains an incident.

## Concept

This is log analysis applied to a real reconstruction. Given a set of logs from a scenario, you **find the relevant events** (W4.1), **correlate** them across sources into a sequence (W4.2), and **interpret** what happened — initial access, actions taken, impact. You report an **incident timeline** where each step is backed by the specific log evidence, with appropriate confidence (what the logs prove vs suggest) and noting gaps (logs that would have helped but weren't available). This log-based incident reconstruction is a core DFIR deliverable — the account that tells an organisation what happened, how, and what the attacker did, so they can respond and prevent recurrence.

## Watch it done

Fatmata reconstructs the incident from the logs: suspicious login, privilege use, data access, each step tied to its log entry and correlated into a clean timeline. She flags one step as inferred (a gap where a log was missing) and notes what log would have confirmed it. 'Here's what happened, backed by the evidence, honest about the gaps,' she says. 'That's what lets KFL respond correctly.'

## Lab

1. Given the logs from a simulated incident, find the relevant events and correlate them into a sequence.
2. Interpret the sequence (initial access, actions, impact).
3. Report an incident timeline with the log evidence for each step, stating confidence and gaps.
4. Commit the incident reconstruction.

## Your variation

Add a 'what logging would have helped' note — gaps that made the reconstruction harder — which is actionable advice for KFL.

## Workplace note

Reconstructing an incident from logs — a timeline backed by evidence, honest about gaps — is a core DFIR deliverable. It's how an organisation learns what happened and how to prevent it, which is the whole purpose of the investigation.
