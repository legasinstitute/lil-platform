---
id: m2-charts-that-answer-questions
lang: en
title: "Charts that answer a question"
minutes: 150
outcomes:
  - "Choose the right chart for the question."
  - "Build column and line charts in Calc."
  - "Title and label charts so they stand alone."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** Two charts for the meeting

I want two charts: one that shows which routes bring in the most money, and one that shows how busy we were day by day in January.

## Concept

**Start from the question**, then pick the chart:

| Question | Chart |
|---|---|
| Compare categories (routes, drivers) | **Column** or **bar** (bar when labels are long). Sort largest to smallest. |
| Change over time (days, months) | **Line** |
| Parts of a whole, 2 to 5 parts | Pie (only then); otherwise use bars |
| Relationship between two numbers | Scatter (XY) |

**Every chart needs**: a title that states the point ("Freetown-Makeni earns the most"), axis titles with units (Le, parcels), a value axis that starts at zero for columns and bars, and no decoration (no 3D, no shadows).

**Build it**: select the data (labels and values), **Insert > Chart**, pick the type, set titles in the wizard. Double-click a chart to edit it; right-click an element to format it.

**Daily totals** first: make a pivot with date as rows and Sum of parcels, then chart that.

**Interactive:** Which chart?. Four questions about the same January. Each one needs a different picture.

**Microsoft Office:** Insert > Recommended Charts; Chart Elements (+) for titles.

## Watch it done

Mohamed sorts his route pivot by fees (largest first), selects routes and sums and inserts a **Column** chart titled "Freetown-Makeni brings in the most fees, January 2027", y-axis "Fees (Le)". He makes a pivot of parcels by date, inserts a **Line** chart titled "Daily parcels, January 2027", y-axis "Parcels".

## Lab

1. In `OFFICE/W03/analysis.ods`, make a column chart of total fees by route, sorted largest first, with a title and axis titles.
2. Make a daily parcels total (a pivot with date as rows) and a line chart of it, with titles.
3. Save and run `lil-check of-w03-m2`.

## Your variation

Copy one chart into a Writer document (Edit > Paste Special > as image or as an object). Which keeps it editable?

## Check

Answer the questions in this Mission's check.

## Workplace note

A good chart lets a manager understand a month in five seconds. A bad one wastes the meeting. The title that states the point is the habit that separates the two.
