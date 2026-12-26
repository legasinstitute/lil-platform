---
id: m2-readiness
lang: en
title: "Forensic readiness and anti-forensics awareness"
minutes: 120
outcomes:
  - "Improve an organisation's forensic readiness."
  - "Recognise anti-forensics."
  - "Design for investigability."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Make an organisation investigable

Investigations are far easier when an organisation is prepared for them. Learn forensic readiness — the logging, retention and processes that make future incidents investigable — and anti-forensics awareness (how evidence gets destroyed or hidden), to advise KFL on being ready.

## Concept

**Forensic readiness** is preparing *before* an incident so investigations are possible and effective: adequate **logging** (the right events, enough detail), sensible **retention** (logs kept long enough — many incidents are discovered months later), **time synchronisation** (so timelines across systems align), and **processes** (evidence-handling, who to call). The payoff is huge: a ready organisation can reconstruct an incident; an unready one often can't (no logs, nothing retained, clocks adrift). You also understand **anti-forensics** — techniques to destroy or hide evidence (log clearing, timestamp manipulation, wiping, encryption) — not to use them, but to **recognise** them (their traces are themselves evidence) and to **design against** them (tamper-resistant logging, off-system log storage). You advise KFL on improving its forensic readiness.

## Watch it done

Fatmata reviews KFL's readiness: logs too sparse and not retained, clocks unsynchronised — an incident now would be hard to investigate. She recommends better logging, longer retention, time sync, and off-system log storage (so an attacker can't clear the logs that catch them). 'Readiness is what makes future investigations possible,' she says. 'And storing logs off-system defeats the first thing attackers do — clear them.'

## Lab

1. Assess an organisation's forensic readiness (logging, retention, time sync, processes).
2. Recommend improvements that make future incidents investigable.
3. Explain anti-forensics techniques enough to recognise and design against them (not to use them).
4. Commit the readiness assessment and recommendations.

## Your variation

Explain why storing logs off the system that generates them is a key defence against anti-forensics.

## Workplace note

Forensic readiness is what makes future investigations possible — the difference between reconstructing an incident and being blind to it. Advising on readiness, and designing against anti-forensics, is high-value preventive work that pays off exactly when it's needed most.
