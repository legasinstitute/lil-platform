---
id: m1-methodical
lang: en
title: "Methodical troubleshooting"
minutes: 120
outcomes:
  - "Apply a structured troubleshooting method."
  - "Localise a fault to a layer."
  - "Avoid flailing."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Troubleshoot like a professional

Random fixes waste hours. Learn a structured troubleshooting method — define the problem, localise it to a layer, test hypotheses, fix and verify — and apply it to a network fault, so you diagnose by reasoning, not luck.

## Concept

Good troubleshooting is a method, not a knack. A reliable approach: **define** the problem precisely (what, who, since when, what changed), **localise** it (which layer? use the model — can you ping by IP but not name? that's DNS, not routing), form a **hypothesis**, **test** it with one change, and **verify** the fix (and that you didn't break something else). Work the layers systematically (physical/link up, or application down) rather than guessing. This structure turns a vague 'it's broken' into a localised, tested fix — and crucially stops you making random changes that create new problems.

## Watch it done

Aminata gets 'the app is down'. She defines it (which users, since a config change), localises (ping by IP works, by name fails → DNS), hypothesises (bad DNS record), tests (dig confirms), fixes and verifies. Fifteen minutes, no flailing. 'Define, localise, hypothesise, test, verify,' she says. 'Method beats luck every time, and it won't create new problems.'

## Lab

1. Write out a structured troubleshooting method (define, localise, hypothesise, test, verify).
2. Apply it to a network fault (real or injected), showing your reasoning at each step.
3. Localise the fault to a layer before fixing.
4. Commit the method and the worked diagnosis.

## Your variation

Add the 'what changed?' question to your method and explain why it's often the fastest route to the cause.

## Workplace note

A structured troubleshooting method is what separates engineers who fix problems quickly and safely from those who flail and sometimes make things worse. It's one of the most valuable transferable skills in all of IT.
