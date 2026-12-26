---
id: m3-troubleshooting-project
lang: en
title: "Project: diagnose a set of network faults"
minutes: 180
outcomes:
  - "Diagnose varied faults methodically."
  - "Use monitoring and capture together."
  - "Report each diagnosis with evidence."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Prove you can fix what breaks

Prove your diagnostic skill: face a set of injected network faults — at different layers (a bad route, a DNS failure, a firewall block, high loss) — and diagnose each methodically, using your tools and monitoring, reporting the cause, evidence and fix for every one.

## Concept

This is the week applied: a battery of faults across the stack, each diagnosed with your **method** (W9.1), your **tools** (ping, traceroute, dig, Wireshark, monitoring) and your **model** (localise to a layer). For each fault you report: the symptom, how you localised it, the evidence (the specific command output or packet that proved it), the cause, and the fix. The variety is the point — a routing fault, a DNS fault, a firewall fault and a performance fault each look different and need different tools, and handling all of them shows real, general troubleshooting skill rather than one memorised fix.

## Watch it done

Aminata faces five injected faults. For each she works the method: a cross-subnet failure (missing route, shown by traceroute), a 'site down' (DNS record, shown by dig), a blocked service (firewall, shown by the drop log), high latency (loss, shown by ping/capture). Each reported with its proving evidence and fix. 'Different faults, same method, the right tool each time,' she says. 'That's troubleshooting.'

## Lab

1. Face a set of injected faults at different layers (routing, DNS, firewall, performance).
2. Diagnose each methodically, using the right tool and localising to a layer.
3. Report each with symptom, evidence, cause and fix.
4. Commit the full troubleshooting report.

## Your variation

Rank the faults by how long each took and note what would have found the slowest one faster — reflecting on your own method.

## Workplace note

Being able to methodically diagnose a variety of network faults — with evidence — is the capstone troubleshooting skill and exactly what network operations roles test for. It proves general competence, not one memorised trick.
