---
id: m1-data-in-totals-out
lang: en
title: "Data in, totals out"
minutes: 150
outcomes:
  - "Import a CSV file correctly into LibreOffice Calc."
  - "Write SUM, AVERAGE and COUNTIF formulas."
  - "Keep raw data and results on separate sheets."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** January in numbers

Dispatch exported January's deliveries as a CSV file. I need five numbers for the managers' meeting: total fees, total parcels, average weight, how many were delivered and how many were late. Make it so I can trust them and update them next month.

## Concept

**CSV** (comma-separated values) is plain text: one row per line, commas between columns. Every system can export it. When you open one, Calc shows the **Text Import** dialog: choose **Comma** as separator, **UTF-8** as character set, and check the preview. Numbers must show right-aligned (numbers) not left-aligned (text); dates should be recognised.

**Tidy data**: one row per delivery, one column per fact, one header row, no blank rows, no totals mixed into the data. Keep raw data on a sheet called **Data** and results on a sheet called **Summary**. Never type over raw data.

**Formulas** start with `=`. They recalculate when data changes, which is why we never type results by hand.

| Need | Formula (LibreOffice and Excel) |
|---|---|
| Add up | `=SUM(Data.F2:F241)` (Excel: `=SUM(Data!F2:F241)`) |
| Average | `=AVERAGE(Data.E2:E241)` |
| Count rows matching a value | `=COUNTIF(Data.G2:G241;"late")` |
| Count numbers | `=COUNT(Data.D2:D241)` |

LibreOffice separates function arguments with `;` (it also accepts `,` in English settings). Excel uses `,`. A reference to another sheet is `Data.F2` in LibreOffice and `Data!F2` in Excel; clicking the cell while typing a formula writes it for you.

**Check your numbers**: select a column and read the **Sum** and **Count** in the status bar; they must match your formulas.

**Visual:** the step-through "From CSV to summary" shows the import dialog, the Data sheet and the Summary formulas.

**Microsoft Office:** Excel opens CSV with Data > From Text/CSV; formulas are the same with `,` and `!`.

## Watch it done

Mohamed opens `deliveries-jan.csv`, picks Comma and UTF-8, and confirms 240 rows plus the header. He renames the sheet to **Data** (right-click the tab > Rename), adds a sheet **Summary**, types the labels in column A and the formulas in column B, clicking across to the Data sheet to select ranges. He selects the fee column and compares the status bar sum with his formula: they match.

## Lab

1. Run `lil-check seed of-w02`, then open `OFFICE/W02/deliveries-jan.csv` in Calc (Comma separator, UTF-8).
2. Rename the sheet to **Data**. Save as `OFFICE/W02/deliveries.ods` (ODF Spreadsheet).
3. Add a sheet **Summary** with labels in column A: Total fees, Total parcels, Average weight, Delivered, Late. Put a formula next to each (SUM, SUM, AVERAGE, COUNTIF, COUNTIF).
4. Format fees with thousands separators and two decimals (Format > Cells > Numbers).
5. Run `lil-check of-w02-m1`.

## Your variation

Add **Returned** and **Late %** (late divided by all deliveries, formatted as a percentage).

## Check

Answer the questions in this Mission's check.

## Workplace note

Most office data arrives as CSV exports. Being able to import it cleanly and produce trustworthy totals in minutes is a skill tested in nearly every office job interview.
