---
id: m2-sampling-and-testing
lang: en
title: "Sampling and testing a control"
minutes: 180
outcomes:
  - "Explain populations and samples."
  - "Test a sample against control criteria."
  - "Record exceptions precisely."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Test the access approval control

Control: every access request must be approved before access is granted. Here are February's 60 requests (`access-requests.csv`) and the auditor's sample of 15 (`sample.txt`). Test them.

## Concept

**Population**: all items the control applied to in the period (60 requests). **Sample**: a subset tested when testing all is not practical; chosen randomly or systematically so it represents the population. Small populations are often tested in full.

**Test steps**: for each sampled item, compare it with the **criteria** (approved, and approval date not after the grant date). Record each result: `ok`, `no_approval`, `approved_after_grant`.

**Exceptions** are failures. Two exceptions out of 15 may mean the control is not operating effectively; auditors then extend testing or report a finding. Never "fix" the evidence during testing; record what you found.

**Interactive:** Testing a sample. 60 access requests in the quarter. Test 15 of them. What do four mistakes tell you?

## Watch it done

Ngozi tests AR009: no approval date: no_approval. AR003: approved the same day it was granted: ok.

## Lab

1. Read `GRC/G6/access-requests.csv` and `GRC/G6/sample.txt`.
2. Write `GRC/G6/test-results.csv` (`id,result`) for the 15 sampled requests: `ok`, `no_approval`, `approved_after_grant`.
3. Run `lil-check grc-g6-m2`.

## Your variation

Test the whole population with a Calc formula. Did the sample give a fair picture?

## Check

Answer the questions in this Mission's check.

## Workplace note

Control testing is the core skill of IT auditors and second-line assurance teams.
