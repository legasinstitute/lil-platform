---
id: m1-describing-data
lang: en
title: "Describing data"
minutes: 180
outcomes:
  - "Calculate mean, median, standard deviation and percentiles."
  - "Choose the right summary for skewed data."
  - "Explain spread to managers."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** How long do Lagos city deliveries take?

Lagos promises 24 hours in the city. Describe how long delivered city parcels actually take (see `questions.md`).

## Concept

- **Mean**: the average; pulled by extreme values.
- **Median**: the middle value; robust to extremes. With skewed data (a few very late parcels) report both.
- **Standard deviation** (sample, n-1): typical distance from the mean. pandas `std()` is the sample version; Calc `STDEV()` too.
- **Percentiles**: the 90th percentile (p90) is the time within which 90% of parcels arrive; great for promises. pandas `quantile(0.9)` and Calc `PERCENTILE()` use linear interpolation.
- Always give the **count**: a mean of 5 parcels means little.

For managers: "Half of Lagos city parcels arrive within X hours; 9 in 10 within Y hours."

**Interactive:** Mean, median and p90. How long does a parcel take? Three honest answers to one question.

## Watch it done

Achieng filters Lagos, city, delivered, then `df['actual_hours'].describe(percentiles=[0.9])`.

## Lab

1. Run `lil-check seed da-d7`. Filter `DATA/D7/deliveries.csv` to Lagos, city route, delivered.
2. Write `DATA/D7/descriptive-answers.csv` (`question,answer`) for q1 to q5 (2 decimals).
3. Run `lil-check da-d7-m1`.

## Your variation

Write one sentence for managers using the median and p90.

## Check

Answer the questions in this Mission's check.

## Workplace note

Clear descriptive statistics are the foundation of every performance report.
