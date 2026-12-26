---
id: m3-scope-and-statement-of-applicability
lang: en
title: "Scope and Statement of Applicability (module proof)"
minutes: 240
outcomes:
  - "Define an ISMS scope."
  - "Write a Statement of Applicability excerpt."
  - "Justify inclusions and exclusions."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Draft our scope and SoA

If we go for certification, the auditor will start with our scope and SoA. Draft both for KFL Freetown and Accra. This is your module proof.

## Concept

**Scope**: what the ISMS covers: offices, services (parcel delivery, tracking), systems, people, and interfaces with other parts of the group or suppliers. Exclusions must be justified and must not hide risky areas.

**Statement of Applicability** lists each Annex A control with: applicable (yes/no), **justification** (the risk, law or contract that requires it, or why it does not apply), and **status** (implemented, partial, planned, not applicable). Auditors read it closely.

Write controls in your own words (for example "A.8.13-style: backup of information" is fine as a reference; do not copy the standard's text).

**Interactive:** A row in the SoA. Yes, no, why, how far. Four small fields in which auditors find the most.

## Watch it done

Ngozi writes: "Secure development: not applicable; KFL buys its tracker system and does no software development. Reviewed yearly."

## Lab: module proof

1. Write `GRC/G3/soa.csv` (`control,applicable,justification,status`) with at least 12 controls, including at least one justified exclusion.
2. Write `GRC/G3/isms-scope.md` (200+ words) with sections Scope, Interested parties, Boundaries, Exclusions.
3. Run `lil-check grc-g3-m3`, then submit for tutor review.

## Your variation

Which exclusion would an auditor challenge first? Explain.

## Check

Answer the questions in this Mission's check.

## Workplace note

Scope and SoA drafting is typical work for junior ISO 27001 consultants.
