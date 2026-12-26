---
id: m3-statistics-report
lang: en
title: "Statistics report (module proof)"
minutes: 240
outcomes:
  - "Measure correlation and interpret it carefully."
  - "Write a statistics report for decisions."
  - "State limitations honestly."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Does weight slow deliveries?

Managers think heavy parcels cause late deliveries. Check the correlation between weight and delivery time, and write a statistics report covering your D7 work. This is your module proof.

## Concept

**Pearson correlation (r)** measures linear association from -1 to +1: `df["weight_kg"].corr(df["actual_hours"])` or Calc `CORREL()`. Rough guide: below 0.1 negligible, 0.1-0.3 weak, 0.3-0.5 moderate, above 0.5 strong (context matters).

**Correlation is not causation**: other factors (route, office, driver) may drive both; here route dominates delivery time. Look at scatter plots and compare within groups before concluding.

**Report sections**: Question, Data (filters, counts), Method, Results (numbers with plain explanations), Limitations (confounders, data quality, sample size), Recommendation.

**Interactive:** Weight against hours. Do heavy parcels take longer? Everyone in the depot thinks so. Look at the numbers.

## Watch it done

Achieng finds r close to zero across all delivered parcels: weight explains almost nothing; route and office matter far more.

## Lab: module proof

1. Calculate Pearson r between weight_kg and actual_hours for delivered parcels.
2. Write `DATA/D7/stats-report.md` (250+ words) with sections Question, Data, Method, Results, Limitations, Recommendation, stating r (3 decimals) and explaining correlation versus causation.
3. Run `lil-check da-d7-m3`, then submit for tutor review.

## Your variation

Calculate r separately for city and regional routes. Does it change?

## Check

Answer the questions in this Mission's check.

## Workplace note

Careful statistical reasoning prevents costly decisions based on myths.
