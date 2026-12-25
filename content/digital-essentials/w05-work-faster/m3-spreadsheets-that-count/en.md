---
id: m3-spreadsheets-that-count
lang: en
title: "Spreadsheets that count"
minutes: 180
outcomes:
  - "Enter and structure data as a clean table."
  - "Use formulas: SUM, AVERAGE, COUNTIF, SUMIF, IF, with relative and absolute references."
  - "Sort, filter, freeze headers and make one chart that answers a question."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Which route makes us money?

Hawa from accounts exported January's deliveries: 186 rows. The owners meet on Friday and want to know three things: revenue per route, which customers are late paying, and whether fuel is eating our profit on the Kenema route. Please build the sheet and one chart. Numbers must be right; they will make decisions on them.

## Concept

**A clean table** is the foundation of every report:

- one header row, one record per row, one kind of data per column;
- no blank rows or merged cells inside the data;
- dates as real dates, numbers as numbers (no "Le" typed in the cell; use number formatting);
- the raw data on one sheet, calculations and charts on others.

**Formulas** start with `=` and recalculate when data changes.

| Formula | Example | Result |
|---|---|---|
| `SUM` | `=SUM(F2:F187)` | Total revenue |
| `AVERAGE` | `=AVERAGE(F2:F187)` | Average delivery value |
| `COUNTIF` | `=COUNTIF(D2:D187;"Bo")` | Number of Bo deliveries |
| `SUMIF` | `=SUMIF(D2:D187;"Bo";F2:F187)` | Revenue from Bo |
| `IF` | `=IF(H2>30;"Late";"OK")` | Flag payments over 30 days |

LibreOffice uses `;` between arguments by default in many locales; Excel uses `,` in English settings. The functions are the same.

**Relative and absolute references.** When you copy `=F2*G2` down, it becomes `=F3*G3`: the reference is **relative**. To keep pointing at one cell, such as a fuel price in `K1`, make it **absolute** with dollar signs: `=E2*$K$1`. Press **F4** (both programs) to toggle.

**Looking up a value in another table (VLOOKUP / XLOOKUP).** When you need to pull a matching value from another table — a price for a product code, a depot's manager for a depot name — use a lookup. The classic is `VLOOKUP(value, table, column_number, FALSE)`, but it has real traps: it only looks to the **right** of the match, needs `FALSE` for an exact match, and **breaks if someone inserts a column** (the column number is now wrong). Newer Excel and LibreOffice have **`XLOOKUP(value, lookup_column, return_column)`**, which looks in any direction, survives inserted columns, and defaults to exact match — prefer it for new work. Either way, a lookup replaces hand-copying values between sheets, which is exactly where copy-paste errors creep in.

**Stop bad data at the door (data validation).** `Data > Validity` (LibreOffice) / `Data > Data Validation` (Excel) restricts what a cell will accept — a date, a number in a range, or a value from a list (Bo / Kenema / Kissy). It prevents the typos that quietly break totals (a depot typed "bo " with a trailing space won't match "Bo" in a SUMIF).

**Sort and filter.** **Data > Sort** reorders rows (select the whole table, not one column, or rows get scrambled). **AutoFilter** (LibreOffice: **Data > AutoFilter**; Excel: **Data > Filter**) shows only the rows you choose. **Freeze** the header row (LibreOffice: **View > Freeze Cells > Freeze First Row**; Excel: **View > Freeze Panes**).

**One chart, one question.** "Revenue by route" is a bar chart. "Revenue over the month" is a line chart. Pie charts only for parts of one whole, with few parts. Title the chart with the answer: "Bo earns 41% of revenue".

**Check your numbers — this is not optional.** Total by route should add up to the grand total; spot-check three rows by hand; make sure a lookup returned the value you expected, not `#N/A`. A wrong number presented confidently is worse than no number — and spreadsheet mistakes are not harmless. A single Excel error in a famous 2010 economics paper (Reinhart and Rogoff) reversed its conclusions once corrected, after it had been cited to justify national austerity policy. JP Morgan's "London Whale" loss ran through risk spreadsheets filled in by manual copy-paste, with formula errors that understated the danger. In 2020, Public Health England **lost nearly 16,000 COVID-19 cases** because an old Excel format silently dropped rows, delaying contact tracing. The group that studies these (EuSpRIG) has catalogued errors totalling billions. The lesson the professionals draw is blunt: people are **overconfident** about spreadsheets because they rarely test them — so build the checks in, and have someone else look.

**Visual:** the interactive "Copy the formula" shows `=E2*K1` and `=E2*$K$1` being filled down ten rows side by side, highlighting which cells each copy points to.

## Watch it done

Mariama builds the route summary in LibreOffice Calc:

1. She checks the data: 186 rows, no blank rows, column F (revenue) is numbers. She freezes the first row and turns on AutoFilter.
2. On a new sheet `Summary` she lists the routes in A2:A5 and in B2 writes `=SUMIF(Data.$D$2:$D$187;A2;Data.$F$2:$F$187)`, then fills down. (In Excel the sheet reference is `Data!$D$2:$D$187`.)
3. She adds `=SUM(B2:B5)` and compares it with the total of column F on the data sheet. They match.
4. She selects A1:B5, inserts a bar chart, and titles it with the finding.

## Lab

Your Lab Kit puts `W05/kfl-deliveries-2027-01.csv` (186 invented rows: date, customer, route, pallets, distance km, revenue, invoice date, days unpaid) in your folder.

1. Open the CSV in LibreOffice Calc (or Excel). Fix the four data problems planted in it (a blank row, revenue typed as text with "Le", a date as text, a duplicate row) and record each fix.
2. Freeze the header row and turn on filters.
3. On a `Summary` sheet: revenue and number of deliveries per route (`SUMIF`, `COUNTIF`), with a check total.
4. Add a column `Status` with `IF` that marks invoices unpaid over 30 days as "Late". Filter to list late customers and their total owed.
5. In cell `K1` enter a fuel cost of 32 per km. Add a column for fuel cost per delivery using an absolute reference, and calculate profit per route after fuel.
6. Make one chart that answers "Which route earns most after fuel?", titled with the answer.
7. Write three sentences for the owners: the answer to each of their three questions.
8. Save as `.ods` (or `.xlsx`) named by the rule. Also export the `Summary` sheet as `W05/summary.csv` with the columns route, deliveries, revenue, fuel, profit.
9. Run `lil-check w05-m3`. It recomputes the answers from the raw data and compares them with your summary.

## Your variation

The owners ask: "If fuel goes up 15%, is Kenema still profitable?" Change one cell to answer it, and write one sentence on why your sheet made this a 10-second question.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: turn raw delivery data into a clean, formula-driven report (totals, per-route breakdown, a flag column, a lookup, one chart that answers a question) and prove your numbers reconcile.

## Workplace note

Spreadsheet errors have cost real companies and governments large sums: a formula range that missed rows, numbers typed over formulas, a sort that scrambled columns. Professionals protect formula cells, keep raw data separate and untouched, add check totals, and have someone else review any sheet used for a big decision. You will go further with data in Computing Core.
