---
id: m3-capture-project
lang: en
title: "Project: capture and diagnose a network problem"
minutes: 150
outcomes:
  - "Reproduce and capture an issue."
  - "Diagnose it from the packets."
  - "Report the finding and fix."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Diagnose a real problem from packets

Use packet analysis to diagnose a real (or injected) network problem: capture the traffic, read what's actually happening, identify the cause, and report it with evidence — the way a network or security engineer proves what went wrong.

## Concept

This is packet analysis applied to a real diagnosis. You reproduce a problem (a connection that fails, is slow, or behaves oddly — you can inject one, e.g. a blocked port, a DNS failure, heavy retransmission), **capture** it, and **read the evidence**: retransmissions and resets point to loss or a closed port; a failed DNS query points to name resolution; a RST points to a refused connection. You identify the cause **from the packets** and report it with the specific evidence. This evidence-based diagnosis — 'here's the packet that proves it' — is what makes packet analysis so powerful and trusted.

## Watch it done

Aminata injects a problem: a service appears unreachable. She captures, sees the SYN sent but a RST coming back — the port is closed/refused, not a routing issue. She reports it with the exact packets as proof and the fix (open the port). 'I didn't guess,' she says. 'The packets proved it. That's the difference.'

## Lab

1. Reproduce or inject a network problem (failed/slow/odd connection).
2. Capture the traffic and read the evidence (retransmissions, RSTs, failed lookups).
3. Identify the cause from the packets and determine the fix.
4. Report the diagnosis with the specific packet evidence; commit it.

## Your variation

Add a one-line 'how I knew' for your diagnosis — the exact packet feature that proved the cause — the heart of evidence-based troubleshooting.

## Workplace note

Diagnosing a problem from packet evidence — and proving it — is the top tier of network troubleshooting. It's also central to security work (intrusion analysis) and backend debugging. Evidence beats guesswork every time.
