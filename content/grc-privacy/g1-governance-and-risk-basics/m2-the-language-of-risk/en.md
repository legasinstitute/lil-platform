---
id: m2-the-language-of-risk
lang: en
title: "The language of risk"
minutes: 150
outcomes:
  - "Tell threats, vulnerabilities, impacts, controls and risks apart."
  - "Write a risk statement properly."
  - "Avoid vague risks like 'cyber attack'."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Our risk list is a mess

Managers sent risk ideas mixing threats, weaknesses and controls. Classify the statements in `statements.csv` so we use the same language everywhere.

## Concept

- **Threat**: something that could cause harm (criminals, floods, a careless employee).
- **Vulnerability**: a weakness a threat could use (unpatched server, no MFA, staff who can install anything).
- **Impact**: the consequence if it happens (lost money, fines, lost trust, harm to people).
- **Control**: a measure that reduces likelihood or impact (MFA, backups, training, locks).
- **Risk**: the possibility of a threat using a vulnerability to cause an impact.

**A good risk statement** names all three parts: "**Ransomware** (threat) could encrypt the tracker database **because backups are online and writable** (vulnerability), **stopping deliveries for days** (impact)." Statements like "cyber attack" or "no MFA" are not risks: one is a threat, the other a vulnerability.

**Likelihood and impact** are rated later (G4). **Risk appetite** is how much risk the board accepts to reach its goals; **tolerance** is the acceptable variation around it.

**Interactive:** A risk statement. 'Ransomware' is not a risk. Add two parts and it becomes one the board can decide on.

## Watch it done

Ngozi reads V5: ransomware, writable online backups, deliveries stopped for days: all three parts, so it is a risk. V9, "daily offline backups tested monthly", is a control.

## Lab

1. Read `GRC/G1/statements.csv`.
2. Write `GRC/G1/vocabulary.csv` (`id,term`) with `threat`, `vulnerability`, `impact`, `control` or `risk`.
3. Run `lil-check grc-g1-m2`.

## Your variation

Rewrite three of the non-risk statements as full risk statements.

## Check

Answer the questions in this Mission's check.

## Workplace note

Clear risk language is what makes registers useful to boards instead of long lists nobody can act on.
