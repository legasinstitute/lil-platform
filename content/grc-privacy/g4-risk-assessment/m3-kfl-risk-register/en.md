---
id: m3-kfl-risk-register
lang: en
title: "The KFL risk register (module proof)"
minutes: 300
outcomes:
  - "Build a complete risk register."
  - "Record owners, controls and residual risk."
  - "Keep scores consistent."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Our first real register

Build KFL's information risk register: at least ten risks across our offices, with owners, controls and residual scores. This is your module proof.

## Concept

**Register columns** (KFL): `id, risk, owner, likelihood, impact, inherent_score, treatment, controls, residual_likelihood, residual_impact, residual_score`.

- **Risk** as a full statement (G1).
- **Owner**: a named role with authority (Head of Operations), not "IT".
- **Controls**: existing or planned controls that justify the residual score.
- **Residual** score must not be higher than inherent.
- Review the register at least quarterly and after major incidents or changes.

Spreadsheet tips: use LibreOffice Calc, formulas for scores, data validation lists for treatment, conditional formatting for ratings; export as CSV for the check.

**Interactive:** A row in the register. Eleven columns for one risk. Fill them in one by one, and find the mistake in the next row.

## Watch it done

Ngozi's row: R1 ransomware on tracker; owner Head of IT; 4 x 5 = 20; mitigate; offline daily backups, EDR, MFA; residual 2 x 4 = 8.

## Lab: module proof

1. Write `GRC/G4/risk-register.csv` with at least ten risks and all columns above (build it in Calc, export as CSV).
2. Run `lil-check grc-g4-m3`, then submit for tutor review.

## Your variation

Add a column `review_date` and a short note on which risks you would review monthly.

## Check

Answer the questions in this Mission's check.

## Workplace note

Risk registers are the core document of GRC. A clean, consistent one is strong portfolio evidence.
