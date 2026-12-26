---
id: m1-the-right-chart
lang: en
title: "The right chart"
minutes: 150
outcomes:
  - "Match chart types to questions."
  - "Avoid misleading designs."
  - "Use colour with purpose."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Which chart for what?

Our reports use pie charts for everything. For each question in `chart-questions.csv`, choose the right chart.

## Concept

- **bar**: compare categories (sort them).
- **line**: change over time.
- **scatter**: relationship between two numbers.
- **histogram**: distribution of one number.
- **box** plot: compare distributions between groups.
- **heatmap**: a value across two categories (office x month).
- **pie**: parts of a whole with few parts (2 to 4), use sparingly.
- **kpi** card: one headline number with context (target, change).

Design: axis from zero for bars, labelled axes with units, titles that state the point, consistent colours, highlight only what matters, colour-blind-safe palettes, no 3D.

**Interactive:** Which chart?. Six questions from Achieng's week. For each one name what is being compared.

## Watch it done

Achieng picks a box plot for V7, comparing delivery-time spread across offices: it shows medians, quartiles and outliers side by side.

## Lab

1. Run `lil-check seed da-d8` and read `DATA/D8/chart-questions.csv`.
2. Write `DATA/D8/chart-choices.csv` (`id,chart`): `bar`, `line`, `scatter`, `histogram`, `box`, `heatmap`, `pie`, `kpi`.
3. Run `lil-check da-d8-m1`.

## Your variation

Find a chart in a report you have seen that used the wrong type. Redraw it on paper.

## Check

Answer the questions in this Mission's check.

## Workplace note

Chart choice is what makes analysis understood in seconds.
