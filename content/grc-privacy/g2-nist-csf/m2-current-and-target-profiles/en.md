---
id: m2-current-and-target-profiles
lang: en
title: "Current and target profiles"
minutes: 180
outcomes:
  - "Explain CSF profiles."
  - "Calculate gaps and prioritise them."
  - "Recognise that priorities need business input."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Where should we spend first?

We rated our current and target maturity for twelve CSF categories (`profile.csv`, levels 0 to 4, importance 1 to 3). Work out the gaps and tell me the top three priorities.

## Concept

A **profile** describes outcomes for selected CSF categories. The **current profile** says where you are; the **target profile** says where you need to be, given risks, laws, customers and budget. The **gap** between them drives the plan.

KFL rates each category's maturity from 0 (nothing) to 4 (managed and improving). This is KFL's own scale. CSF also has **tiers** (1 Partial to 4 Adaptive) describing the organisation's overall approach; do not confuse the two.

**Prioritising**: gap = target - current; priority score = gap x importance (1 to 3, from the business impact of that area). The highest scores go first, but always check dependencies (you cannot monitor well without an asset inventory) and quick wins.

**Interactive:** Current against target. Money for three things and gaps in five. Let the scores decide.

## Watch it done

Ngozi computes PR.AA: current 1, target 4, gap 3, importance 3, score 9. GV.PO: gap 1, importance 1, score 1: it can wait.

## Lab

1. Read `GRC/G2/profile.csv`.
2. Write `GRC/G2/gaps.csv` (`category,gap,priority_score`) for all twelve.
3. Write the three category codes with the highest priority scores in `GRC/G2/top3.txt`, separated by commas.
4. Run `lil-check grc-g2-m2`.

## Your variation

Which priority would you start first anyway because others depend on it? Write one paragraph explaining why.

## Check

Answer the questions in this Mission's check.

## Workplace note

Profiles turn security into a funded plan. Boards approve budgets when they see gaps and priorities they understand.
