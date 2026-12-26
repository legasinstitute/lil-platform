---
id: m1-answers-from-a-spreadsheet
lang: en
title: "Answers from a spreadsheet"
minutes: 180
outcomes:
  - "Use conditional functions to answer questions."
  - "Build helper columns for metrics."
  - "Check answers two ways."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Four quick numbers

Before the managers' call I need four numbers from `deliveries.csv` (see `questions.md`). Use Calc and show your working.

## Concept

Spreadsheets are still the most used analysis tool. Key functions (LibreOffice; Excel uses `,` instead of `;`):
- `=COUNTIF(C:C;"Lagos")` counts rows matching a value; `=COUNTIFS(C:C;"Lagos";L:L;"delivered")` with several conditions.
- `=AVERAGEIF(C:C;"Accra";I:I)` averages matching rows; `SUMIF`, `SUMIFS` add.
- **Helper columns**: add `on_time` with `=IF(AND(L2="delivered";K2<=J2);1;0)`, fill down, then the on-time rate is `=SUMIF(L:L;"delivered";N:N)/COUNTIF(L:L;"delivered")`.
- Month from a date: `=MONTH(B2)` (make sure the date column is real dates, not text, when importing).

**Check twice**: use the status bar, AutoFilter counts, or a pivot table to confirm each number.

**Interactive:** A helper column. On time or not? One extra column with ones and zeros answers it for every row.

## Watch it done

Achieng adds the `on_time` helper column, fills it down, and calculates the rate. She checks it with a filter: delivered and on_time = 1, divided by delivered: the same number.

## Lab

1. Run `lil-check seed da-d2`, open `DATA/D2/deliveries.csv` in Calc (comma separator) and save as `analysis.ods`.
2. Answer q1 to q4 in `questions.md` using formulas and helper columns.
3. Write `DATA/D2/answers.csv` (`question,answer`).
4. Run `lil-check da-d2-m1`.

## Your variation

Calculate the on-time rate for city and regional routes separately. Which is worse?

## Check

Answer the questions in this Mission's check.

## Workplace note

Fast, checked spreadsheet answers are the bread and butter of junior analyst roles.
