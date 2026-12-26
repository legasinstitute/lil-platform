---
id: m1-sort-filter-pivot
lang: en
title: "Sort, filter and pivot"
minutes: 150
outcomes:
  - "Sort and filter data without damaging it."
  - "Summarise data with a pivot table."
  - "Read a pivot table correctly."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** Which routes carry KFL?

For each route I want the number of deliveries and total fees in January. And I want to be able to look at only the late deliveries for one driver without breaking the data.

## Concept

**Sort** (Data > Sort): always select the whole table first (click inside it; Calc selects the range), and tick "Range contains column labels". Sorting one column alone scrambles your rows: this is a common and costly mistake.

**AutoFilter** (Data > AutoFilter) adds drop-down arrows to the headers. Filtering **hides** rows; it does not delete them. The status bar shows how many rows are visible. Remove the filter before you total, or use `SUBTOTAL(109;...)` which only adds visible rows.

**Pivot table** (Insert > Pivot Table): a summary that groups rows. Drag **route** to Row Fields and **fee_le** to Data Fields (Sum), and **route** again to Data Fields set to **Count**. Calc builds the table on a new sheet. It does not update automatically: right-click > **Refresh** after the data changes.

**Read it carefully**: check the grand total matches your Summary from week 2. If it does not, something was filtered or excluded.

**Interactive:** Building a pivot table. Which route brings in the most? 240 rows become six in under a minute.

**Microsoft Office:** Insert > PivotTable; Data > Filter; the field areas are called Rows and Values.

## Watch it done

Mohamed opens the January data, turns on AutoFilter, chooses status = late and driver = Ibrahim Jalloh: 10 rows visible, 230 hidden. He clears the filters, clicks in the data and inserts a pivot table with route as rows and Sum and Count of fee_le as data. The grand total equals his week 2 total fees.

## Lab

1. Run `lil-check seed of-w03`, open `OFFICE/W03/deliveries-jan.csv` in Calc and save as `OFFICE/W03/analysis.ods`.
2. Add an AutoFilter. Filter to late deliveries for one driver and note how many rows show. Clear the filters.
3. Insert a pivot table: rows = route; data = Count of route (or fee_le) and Sum of fee_le.
4. Check the pivot's grand total against the week 2 Summary.
5. Save and run `lil-check of-w03-m1`.

## Your variation

Make a second pivot: rows = driver, columns = status, data = count. Which driver has the most late deliveries?

## Check

Answer the questions in this Mission's check.

## Workplace note

Pivot tables turn thousands of rows into a management summary in under a minute. They are one of the most valued office skills, and one of the easiest to learn.
