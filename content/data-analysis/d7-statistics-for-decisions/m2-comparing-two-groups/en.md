---
id: m2-comparing-two-groups
lang: en
title: "Comparing two groups"
minutes: 210
outcomes:
  - "Compare proportions between two groups."
  - "Run and interpret a two-proportion z test."
  - "Explain significance and practical importance."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Did the new dispatch method work?

Nairobi trialled a new dispatch method on randomly chosen parcels (group B) against the usual method (group A). Is B really better? Use `ab-test.csv`.

## Concept

**A/B test**: randomly assign units to two versions, compare an outcome. Random assignment makes other differences balance out.

**Two-proportion z test** (pooled):
- pA = on-time A / nA, pB = on-time B / nB, difference = pB - pA.
- pooled p = (on-time A + on-time B) / (nA + nB).
- z = (pB - pA) / sqrt(p(1-p)(1/nA + 1/nB)).
- Two-sided p-value: in Python `math.erfc(abs(z) / math.sqrt(2))`; in Calc `=2*(1-NORM.S.DIST(ABS(z);1))`.
- If p < 0.05 we call the difference **statistically significant** at 5%: unlikely to be chance alone if there were no real difference.

Significance is not importance: also judge the **size** of the difference (7 percentage points is large for operations) and cost. Do not run many tests and report only the significant one.

**Interactive:** The z test, step by step. The new method: 88 percent on time. The old one: 80. A real improvement, or luck?

## Watch it done

Achieng gets pA = 0.788, pB = 0.859, a 7-point gain, and a small p-value: she recommends extending the method, with monitoring.

## Lab

1. Read `DATA/D7/ab-test.csv`.
2. Write `DATA/D7/ab-answers.csv` (`question,answer`) for q1 to q6 as listed in `questions.md`.
3. Run `lil-check da-d7-m2`.

## Your variation

Write two sentences for managers explaining the result without the word 'statistically'.

## Check

Answer the questions in this Mission's check.

## Workplace note

Experiments are how good organisations decide; analysts who run them properly are valued.
