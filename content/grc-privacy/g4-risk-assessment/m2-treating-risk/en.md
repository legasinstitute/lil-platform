---
id: m2-treating-risk
lang: en
title: "Treating risk"
minutes: 150
outcomes:
  - "Explain the four treatment options."
  - "Choose treatments that fit appetite and cost."
  - "Record risk acceptance properly."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** What do we do about each?

For eight risks (`treatment-cases.csv`) decide the treatment.

## Concept

Four options:
- **Mitigate** (reduce): add controls to lower likelihood or impact. The most common choice.
- **Transfer** (share): move financial impact to another party: insurance, contracts, outsourcing. Responsibility for customers' data stays with you.
- **Avoid** (terminate): stop the activity causing the risk, or do not start it.
- **Accept** (tolerate): within appetite, or controls cost more than the expected loss. Acceptance must be **documented and approved** by the right risk owner, with a review date.

Choose by comparing the score with appetite, the cost and effect of controls, and whether the activity is needed at all.

**Interactive:** Four ways to treat a risk. Reduce, share, stop or accept. Four of KFL's risks, and each needs a different answer.

## Watch it done

Ngozi reads T3: storing customers' ID scans the business does not need: avoid, simply do not collect them. T2: cargo theft that cannot be fully prevented, fair insurance available: transfer.

## Lab

1. Read `GRC/G4/treatment-cases.csv`.
2. Write `GRC/G4/treatments.csv` (`id,treatment`) with `mitigate`, `transfer`, `avoid`, `accept`.
3. Run `lil-check grc-g4-m2`.

## Your variation

Write a short risk acceptance record for T1 (who accepts, why, until when).

## Check

Answer the questions in this Mission's check.

## Workplace note

Choosing proportionate treatments, and documenting acceptance, is the judgement that separates analysts from list-keepers.
