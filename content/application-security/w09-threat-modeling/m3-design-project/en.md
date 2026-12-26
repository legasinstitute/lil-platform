---
id: m3-design-project
lang: en
title: "Project: threat model and secure-design a KFL feature"
minutes: 150
outcomes:
  - "Design a feature securely from scratch."
  - "Threat model and mitigate."
  - "Document the secure design."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Design a feature secure from day one

Design a KFL feature to be secure from day one: threat model it, apply secure-design principles, specify its security controls (auth, access control, data protection, input handling), and document a secure design a team could build from — proving you can engineer security in, not bolt it on.

## Concept

This integrates the week into proactive secure engineering. For a realistic KFL feature you produce a **secure design**: a **threat model** (STRIDE, W9.1) identifying the threats, **secure-design principles** (W9.2) applied to the structure, and the specific **security controls** specified — how it authenticates (W3), enforces access control (W4), protects data (W6), handles input (W2), and the relevant client-side protections (W5). It's documented so a development team could build the feature securely from it. This is the opposite of finding bugs after the fact: it's engineering security in from the start, which is where the discipline is heading and the most valuable thing an application-security professional does.

## Watch it done

Hawa designs a KFL feature secure from the start: threat-modeled, principles applied, and every control specified — auth, access control, data protection, input handling — in a design doc a team can build from. 'Security designed in, not bolted on,' she says. 'A team building from this gets a secure feature by default. That's the goal — and it's far cheaper and better than fixing it after launch.'

## Lab

1. Choose a realistic KFL feature and threat model it (STRIDE).
2. Apply secure-design principles and specify its security controls (auth, access control, data protection, input, client-side).
3. Document a secure design a team could build from.
4. Commit the secure design.

## Your variation

Add a 'security acceptance criteria' list the team could test the built feature against — linking design to verification.

## Workplace note

Producing a secure design — threat-modeled, principled, with controls specified — that a team can build from is the pinnacle of proactive application security. Engineering security in from the start is more valuable than any amount of fixing it afterward.
