---
id: m1-scoring-risk
lang: en
title: "Scoring risk"
minutes: 150
outcomes:
  - "Rate likelihood and impact on a 5-point scale."
  - "Calculate and rate risk scores."
  - "Draw a heat map."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Score these ten risks

Managers rated ten risks (`risks.csv`). Calculate scores and ratings, and draw the heat map for the committee.

## Concept

**Qualitative scoring** (used by most organisations):
- **Likelihood** 1 rare, 2 unlikely, 3 possible, 4 likely, 5 almost certain (define each, for example "4: expected within a year").
- **Impact** 1 negligible to 5 severe (define by money, customers, safety, legal, reputation).
- **Score** = likelihood x impact (1 to 25).
- **KFL ratings**: 1-4 **low**, 5-9 **medium**, 10-16 **high**, 20-25 **critical**.

**Heat map**: a 5 x 5 grid, impact across, likelihood up or down, each risk placed in its cell; colours by rating.

**Inherent** risk is before controls; **residual** risk is after controls. Quantitative methods (expected loss in money, FAIR) are used when data allows; mention them but start qualitative.

**Interactive:** The heat map. Place five risks in the grid. Likelihood times impact, and the colour gives the order.

## Watch it done

Ngozi scores R8, phishing steals passwords: likelihood 5, impact 4, score 20: critical. R9, printer leaks old jobs: 1 x 2 = 2: low.

## Lab

1. Run `lil-check seed grc-g4`. Read `GRC/G4/risks.csv`.
2. Write `GRC/G4/scored.csv` (`id,score,rating`).
3. Draw `GRC/G4/heat-map.md` as a 5 x 5 markdown table with the risk IDs in the right cells.
4. Run `lil-check grc-g4-m1`.

## Your variation

Write definitions for impact levels 1 to 5 suitable for KFL (money, customers, legal, safety).

## Check

Answer the questions in this Mission's check.

## Workplace note

Scoring consistently is what makes a risk register comparable across offices and years.
