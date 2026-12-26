---
id: m2-automated-recon
lang: en
title: "Automated reconciliation and exception handling"
minutes: 150
outcomes:
  - "Automate reconciliation."
  - "Handle exceptions and timing."
  - "Alert on real problems."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Reconcile continuously, flag what matters

Manual reconciliation doesn't scale; real systems reconcile automatically and continuously, surfacing only the discrepancies that need a human. Learn to automate reconciliation — running it regularly, handling the routine timing differences, and alerting on the exceptions that signal a real problem.

## Concept

At scale, reconciliation is **automated**: it runs regularly (daily, or continuously), matching records, and — crucially — handling the volume so humans only see what matters. The key is **exception handling**: most discrepancies are **routine timing differences** (a transaction recorded on one side before the other, which resolves next cycle) that the system should recognise and not alarm on; the ones that need attention are the **genuine exceptions** (persistent mismatches, unexpected amounts, missing money) that signal a bug, an operational problem, or fraud. So automated reconciliation **alerts on real problems** without crying wolf over routine timing — the same signal-vs-noise balance as good monitoring. You build automated reconciliation that handles timing differences gracefully and alerts only on genuine exceptions, so a money team can trust it and act on its alerts.

## Watch it done

Adama automates the reconciliation to run daily: it matches everything, recognises and sets aside the routine timing differences (they'll clear tomorrow), and alerts only on the genuine exceptions — a persistent mismatch, missing money. 'Automated and continuous, but quiet unless something is truly wrong,' she says. 'Alert on real problems, not routine timing, or the team learns to ignore the alerts — and then they will miss the real one.'

## Lab

1. Automate your reconciliation to run regularly (handle volume).
2. Recognise and handle routine timing differences without alarming.
3. Alert only on genuine exceptions (persistent mismatches, missing money, unexpected amounts).
4. Commit the automated reconciliation with tests (timing difference ignored; real exception alerted).

## Your variation

Explain why alerting on routine timing differences is as harmful as missing real exceptions.

## Workplace note

Automated reconciliation that handles timing gracefully and alerts only on real exceptions is what makes reconciliation work at scale. Getting the signal-vs-noise balance right — so a money team trusts and acts on the alerts — is exactly what makes a financial system safely operable.
