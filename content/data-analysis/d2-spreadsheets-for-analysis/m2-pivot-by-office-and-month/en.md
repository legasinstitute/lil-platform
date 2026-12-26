---
id: m2-pivot-by-office-and-month
lang: en
title: "Pivot by office and month"
minutes: 150
outcomes:
  - "Summarise data with a two-way pivot table."
  - "Group dates by month."
  - "Export a summary table."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Deliveries by office and month

Make the office-by-month table of delivery counts for the managers' pack.

## Concept

A **two-way pivot table** puts one category in rows and another in columns: office x month. In Calc: select the data, **Insert > Pivot Table**, drag `office` to Row Fields, a month field to Column Fields and `delivery_id` to Data Fields as **Count**.

Calc pivot tables can **group** dates: right-click a date in the pivot > Group > by months. Or add a helper column `month = MONTH(B2)` first (simpler and works everywhere).

**Export**: copy the pivot result, paste as values into a new sheet, tidy headers, then File > Save As CSV for that sheet.

**Interactive:** A two-way pivot. 3,000 rows become a table of four offices and six months. Read it in both directions.

## Watch it done

Achieng adds `month`, builds the pivot, and checks that the grand total is 3,000.

## Lab

1. Build an office x month pivot of delivery counts (months 1 to 6).
2. Write `DATA/D2/pivot.csv` with columns `office,1,2,3,4,5,6` and one row per office.
3. Run `lil-check da-d2-m2`.

## Your variation

Add a row of month totals and a column of office totals. Do they both add to 3,000?

## Check

Answer the questions in this Mission's check.

## Workplace note

Pivot tables are used in almost every management report.
