---
id: m1-is-the-evidence-enough
lang: en
title: "Is the evidence enough?"
minutes: 150
outcomes:
  - "Explain what makes audit evidence sufficient and reliable."
  - "Judge evidence for a control."
  - "Ask for better evidence politely."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Evidence for the auditors

The external auditors arrive next month. Teams sent evidence for eight controls (`evidence.csv`). Which pieces would satisfy an auditor?

## Concept

Auditors test whether a control is **designed** well and **operates** as described over a period. Good evidence is:
- **Relevant**: it shows the control itself, not something nearby (training slides are not proof that people completed training).
- **Reliable**: system-generated or independent beats someone's statement; original beats a copy.
- **Sufficient**: covers the whole population or a proper sample over the period (all four quarters, all laptops).
- **Timely**: from the period being audited, dated.

Weak evidence: verbal assurances, old emails, empty templates, a photo of a blank log. Strong: exports from systems, signed and dated review records, reconciliations of two independent sources (HR leaver list versus account disable dates).

**Interactive:** Evidence strength. Are all laptops at KFL encrypted? Five answers, from 'yes, sure' to proof.

## Watch it done

Ngozi rejects E2: "the IT manager says restores are tested" is a statement, not evidence. She asks for restore test records for each month.

## Lab

1. Run `lil-check seed grc-g6`. Read `GRC/G6/evidence.csv`.
2. Write `GRC/G6/evidence-review.csv` (`id,sufficient`) with `yes` or `no`.
3. Run `lil-check grc-g6-m1`.

## Your variation

For each 'no', write the evidence you would request instead.

## Check

Answer the questions in this Mission's check.

## Workplace note

Preparing and judging evidence is a large part of GRC work before every audit.
