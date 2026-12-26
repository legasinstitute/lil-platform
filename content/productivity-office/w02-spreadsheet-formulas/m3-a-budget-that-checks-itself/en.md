---
id: m3-a-budget-that-checks-itself
lang: en
title: "A budget that checks itself"
minutes: 150
outcomes:
  - "Use absolute references correctly."
  - "Calculate totals, variances and shares."
  - "Highlight problems with conditional formatting."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** Q1 spending against budget

Finance wants to know where we are over budget for the first quarter. `budget-q1.csv` has the budget and the monthly spending. Build a sheet that shows totals, how far over or under we are, and each category's share of spending, with overspending in red.

## Concept

**Variance** = budget minus actual. Positive: under budget (good). Negative: over budget (a problem). Say which way your sign goes in a note, because organisations differ.

**Share of total** = category total divided by the grand total. Format as a percentage. The shares must add to 100%: a quick check.

**Absolute references**: when you fill `=F2/F10` down, it becomes `=F3/F11`, which is wrong. Fix the grand total with dollar signs: `=F2/$F$10`. Press **Shift+F4** (F4 in Excel) to cycle through $F$10, F$10, $F10.

**Conditional formatting** colours cells automatically: **Format > Conditional > Condition**, "cell value is less than 0", style "Bad" (red). When next month's numbers arrive, the colours update themselves.

**Self-checks**: add a check cell, for example `=IF(ROUND(SUM(H2:H9);4)=1;"OK";"CHECK")` to confirm shares add to 100%. This is not busywork. In 2020 England under-reported almost 16,000 COVID cases because a spreadsheet silently hit a row limit and no check caught it; a famous 2013 economics paper reached the wrong conclusion because a formula left out several rows. A sheet that checks itself turns a silent, invisible error into a loud "CHECK".

**Interactive:** Fill down with and without $. What share of the money went to fuel? One formula is right in the first row and wrong in the second.

**Microsoft Office:** F4 for absolute references; Home > Conditional Formatting.

## Watch it done

Mohamed imports the CSV into a sheet **Budget**, adds `total`, `variance`, `share` in F1:H1. F2 `=SUM(C2:E2)`, G2 `=B2-F2`, F10 `=SUM(F2:F9)`, H2 `=F2/$F$10`. He fills down, formats H as percent, adds the conditional format on G2:G9 and a check cell. Fuel and vehicle repairs turn red.

## Lab

1. Run `lil-check seed of-w02` if needed, open `OFFICE/W02/budget-q1.csv` and save as `OFFICE/W02/budget.ods`. Name the sheet **Budget**.
2. Add columns `total`, `variance` (budget minus total) and `share` (of grand total, with an absolute reference).
3. Add a grand total row and a check that shares add to 100%.
4. Add conditional formatting so negative variances are red.
5. Run `lil-check of-w02-m3`.

## Your variation

Change one month's fuel figure. Which cells update and change colour? Undo it.

## Check

Answer the questions in this Mission's check.

## Workplace note

Budget-versus-actual sheets are used in every organisation. A sheet that highlights problems and checks its own totals saves managers from bad decisions.
