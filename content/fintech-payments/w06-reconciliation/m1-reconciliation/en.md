---
id: m1-reconciliation
lang: en
title: "Reconciliation: making the records agree"
minutes: 150
outcomes:
  - "Explain reconciliation and why it's essential."
  - "Match records across systems."
  - "Find and classify discrepancies."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Prove the money all adds up

No matter how careful the code, a money system's records must be independently checked against reality — that's reconciliation. Learn to reconcile: match your records against another authoritative source (the provider, the bank), find the discrepancies, and classify them — the process that proves the money adds up.

## Concept

**Reconciliation** independently verifies that your records match an authoritative external source — your ledger against the **payment provider's** records, against the **bank** statement, against the actual money. You **match** transactions between the two (by ID, amount, date), identify what **doesn't match** — missing on one side, amounts differing, duplicates, timing differences — and **classify** each discrepancy (a timing difference that will resolve, a genuine error that needs investigation, a sign of a bug or fraud). It matters because code has bugs, systems disagree, and money goes astray in ways that only independent checking catches; reconciliation is the safety net that detects problems before they compound. Every serious financial operation reconciles regularly. You build a reconciliation that matches two sets of records and reports the discrepancies by type.

## Watch it done

Adama reconciles her ledger against the provider's records: most transactions match, but a few don't — one missing (a webhook that never arrived), one a timing difference, one an amount mismatch (a real bug). She classifies each. 'Your code can be perfect and the records still drift,' she says. 'Reconciliation is how you find out — independently, regularly. It is the safety net every money system must have.'

## Lab

1. Build a reconciliation that matches your records against an authoritative source (provider/bank records).
2. Identify discrepancies (missing, amount differences, duplicates, timing).
3. Classify each discrepancy (timing, error, needs investigation).
4. Commit the reconciliation with a report of the discrepancies by type.

## Your variation

Explain why reconciliation must use an independent source and can't just re-check your own system against itself.

## Workplace note

Reconciliation is the essential safety net of every money system — independently proving the records agree with reality and catching the discrepancies that code alone can't. Building reconciliation that finds and classifies discrepancies is a core, highly-valued financial-engineering skill.
