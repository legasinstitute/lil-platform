---
id: m2-know-your-columns
lang: en
title: "Know your columns"
minutes: 150
outcomes:
  - "Identify data types and measurement levels."
  - "Know which calculations make sense for each."
  - "Spot identifiers that look like numbers."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Can we average this?

Someone averaged the delivery IDs last week. Look at the columns in `deliveries.csv` and record what kind of data each holds.

## Concept

**Types and what you can do with them**
- **identifier**: labels a row (delivery_id). Never add or average.
- **nominal** (categorical, no order): office, route, status. Count, percentages, mode.
- **ordinal** (ordered categories): ratings 1-5, sizes S/M/L. Median, counts; averages are common but treat with care.
- **discrete** numbers (counts): parcels. All arithmetic; whole numbers.
- **continuous** numbers (measurements): weight_kg, fee_usd, actual_hours. All arithmetic, means, standard deviations.
- **datetime**: date. Group by day, week, month; calculate durations.

Also check **units** (kg, hours, USD), **missing values** (blank ratings mean "not rated", not zero) and **granularity** (one row = one delivery).

**Interactive:** Column types. One row, eight columns. With which of them may you calculate?

## Watch it done

Achieng marks `rating` as ordinal: 1 to 5 in order, but the gap between 4 and 5 is not necessarily the same as between 1 and 2. `delivery_id` is an identifier even though it contains digits.

## Lab

1. Open `DATA/D1/deliveries.csv` in Calc and look at each column.
2. Write `DATA/D1/column-types.csv` (`column,type`) for the ten columns listed in the Concept table: delivery_id, date, office, route, parcels, weight_kg, fee_usd, actual_hours, status, rating. Types: `identifier`, `nominal`, `ordinal`, `discrete`, `continuous`, `datetime`.
3. Run `lil-check da-d1-m2`.

## Your variation

Find one column where a blank means something different from zero, and explain why it matters.

## Check

Answer the questions in this Mission's check.

## Workplace note

Knowing your data types prevents the most embarrassing analysis mistakes.
