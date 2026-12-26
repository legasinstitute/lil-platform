---
id: m2-lookups-and-decisions
lang: en
title: "Lookups and decisions"
minutes: 150
outcomes:
  - "Look up a value from another table with VLOOKUP or XLOOKUP."
  - "Make decisions with IF."
  - "Fill formulas down safely."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** What do the 2027 rates mean?

The new rates per kg start next month (`rates-2027.csv`). Show me, for every January delivery, what we would have charged at the new rate, and mark heavy parcels (over 30 kg) because they need two loaders.

## Concept

**Lookup**: find a value in another table using a key. Here the key is the route.

`=VLOOKUP(B2;$Rates.$A$2:$B$7;2;0)` means: look for B2 (the route) in the first column of the Rates table, return column **2** (the rate), and **0** (or FALSE) means **exact match only**. Always use exact match for codes and names; without it, VLOOKUP may return a wrong row silently.

Newer versions (LibreOffice 24.8 and later, Excel 365) also have `=XLOOKUP(B2;$Rates.$A$2:$A$7;$Rates.$B$2:$B$7)`, which is easier to read. `#N/A` means the key was not found: often a spelling difference or an extra space.

**IF** makes a decision: `=IF(E2>30;"heavy";"standard")`. Test, value if true, value if false.

**Arithmetic**: `=E2*H2` multiplies weight by the new rate. Round money with `=ROUND(E2*H2;2)` if needed.

**Fill down**: type the formula in row 2, select the cell, double-click the small square at the bottom-right corner (the fill handle). Relative references (B2, E2) move down with each row; absolute references ($A$2) stay fixed. That is why the lookup table range has dollar signs.

**Interactive:** A lookup, step by step. Row 2 says Freetown-Bo. Follow VLOOKUP as it fetches the right rate.

**Microsoft Office:** identical functions; use `,` and `!`.

## Watch it done

Mohamed imports the rates CSV into a new sheet **Rates**. In Data he adds headers `new_rate`, `new_fee`, `band` in H1:J1. In H2 he types the VLOOKUP with an absolute range, in I2 `=E2*H2`, in J2 the IF. He selects H2:J2 and double-clicks the fill handle; all 240 rows fill. He spot-checks two rows with a calculator.

## Lab

1. Open `OFFICE/W02/deliveries.ods`. Insert a sheet **Rates** and copy in `rates-2027.csv` (Sheet > Insert Sheet from File, or open and copy).
2. In the Data sheet add headers `new_rate`, `new_fee`, `band`.
3. Fill `new_rate` with a lookup, `new_fee` = weight_kg x new_rate, `band` = heavy if weight_kg is over 30, else standard.
4. Fill down to row 241 and spot-check two rows.
5. Save and run `lil-check of-w02-m2`.

## Your variation

Add a column `change` = new_fee minus fee_le. What is the total increase for January?

## Check

Answer the questions in this Mission's check.

## Workplace note

Lookups join information from different lists: prices to orders, staff IDs to names, codes to descriptions. VLOOKUP and IF are the most requested spreadsheet skills in job adverts.
