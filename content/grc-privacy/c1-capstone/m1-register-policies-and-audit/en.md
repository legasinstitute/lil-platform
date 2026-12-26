---
id: m1-register-policies-and-audit
lang: en
title: "Register, policies and audit"
minutes: 900
outcomes:
  - "Build a group-wide risk register."
  - "Write a coherent policy set."
  - "Plan, test and report an internal audit."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** The GRC baseline

Before the Kigali launch, the board wants a GRC baseline for the whole group. Read `GRC/CAP/brief.md` and deliver the register, policies and audit report.

## Concept

Bring the modules together:
- **Risk register** (G1, G4): 15+ risks across Freetown, Accra, Lagos and Nairobi, including privacy (G7), suppliers (G8) and AI (G9). Use full risk statements and consistent scoring.
- **Policy set** (G5): an information security policy plus two topic policies, in the KFL template.
- **Internal audit** (G6): choose one control area (access approvals, backups, supplier reviews, breach handling), define objective, scope and method, test a sample (you may create a realistic sample), and report findings in five-part form. Map to CSF (G2) and ISO/IEC 27001 themes (G3) where helpful.

Laws differ by office: note which apply (G7), and that Sierra Leone's general data protection law is not yet in force as of late 2026.

**Interactive:** One baseline, four offices. Freetown, Accra, Lagos, Nairobi. One set of rules, one register, and a different law in each city.

## Watch it done

Ngozi's advice: "Start with the register. Policies answer your top risks; the audit tests one control that matters to those risks."

## Lab

1. Run `lil-check seed grc-cap` and read the brief.
2. Write `GRC/CAP/risk-register.csv` (G4 columns, 15+ risks).
3. Write three or more policies in `GRC/CAP/policies/` (G5 template).
4. Write `GRC/CAP/audit-report.md` (500+ words) with sections Objective, Scope, Method, Sample, Findings, Conclusion.
5. Run `lil-check grc-cap-m1`.

## Your variation

Ask someone to read one policy and tell you what they must do differently tomorrow.

## Check

Answer the questions in this Mission's check.

## Workplace note

This baseline is the core of a GRC portfolio: employers can see you can assess, write and test.
