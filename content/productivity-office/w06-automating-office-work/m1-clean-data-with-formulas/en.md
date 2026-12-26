---
id: m1-clean-data-with-formulas
lang: en
title: "Clean data with formulas"
minutes: 150
outcomes:
  - "Clean names and phone numbers with text formulas."
  - "Remove duplicates safely."
  - "Keep the raw data and the clean data apart."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** The customer list is a mess

Customer service typed the overdue-accounts list by hand: capitals, extra spaces, phone numbers in four formats, and some customers twice. Clean it with formulas so we can do this again next month in minutes.

## Concept

Never fix hundreds of cells by hand. **Formulas** do it once, correctly, and can be reused.

| Problem | Formula |
|---|---|
| Extra spaces | `=TRIM(A2)` removes leading, trailing and double spaces |
| Wrong capitals | `=PROPER(TRIM(A2))` gives "Aminata Koroma" |
| Remove characters | `=SUBSTITUTE(B2;"-";"")` |
| Keep only digits | `=REGEX(B2;"[^0-9]";"";"g")` (LibreOffice) |
| Last 8 digits | `=RIGHT(...;8)` |
| Join text | `="+232 "&MID(x;1;2)&" "&MID(x;3;3)&" "&MID(x;6;3)` |

For phones: keep only digits, take the last eight (the local number without 0 or 232), then rebuild as `+232 76 123 456`. Check a few by eye.

**Workflow**: keep the original on a sheet **Raw**; build helper columns with formulas; then copy and **Paste Special > Values only** (Ctrl+Shift+V) into a sheet **Clean**. Values-only stops the clean sheet breaking if Raw changes.

**Duplicates**: after cleaning (so "078220931" and "+232 78 220 931" look the same), use **Data > More Filters > Standard Filter > Options > No duplications** and copy results to Clean, or sort by phone and inspect.

**Interactive:** From messy to clean. Follow one customer through four formulas until the phone number can be dialled.

**Microsoft Office:** TRIM, PROPER, SUBSTITUTE and RIGHT are the same; Data > Remove Duplicates; REGEX is available in Excel 365 as REGEXREPLACE.

## Watch it done

Mohamed imports the CSV into a sheet Raw. In a helper sheet he writes `=PROPER(TRIM(Raw.A2))`, and for the phone `=REGEX(Raw.B2;"[^0-9]";"";"g")`, then `=RIGHT(C2;8)`, then joins the parts with `+232`. He fills down, pastes values into Clean, and filters out duplicates: 15 rows become 12.

## Lab

1. Run `lil-check seed of-w06`. Open `OFFICE/W06/customers-raw.csv` in Calc and save as `OFFICE/W06/customers.ods`. Name the sheet **Raw**.
2. Use formulas to clean names (TRIM, PROPER) and phones (SUBSTITUTE or REGEX, RIGHT/MID) into the form `+232 76 123 456`.
3. Create a sheet **Clean** with columns `name, phone, district, overdue_le` and no duplicates (12 customers). Keep at least the helper formulas in the file.
4. Run `lil-check of-w06-m1`.

## Your variation

Add a column that flags customers who owe more than Le 10,000 using IF.

## Check

Answer the questions in this Mission's check.

## Workplace note

Every office has a messy list. People who can clean one with formulas in minutes, and repeat it next month, quickly become the team's go-to person.
