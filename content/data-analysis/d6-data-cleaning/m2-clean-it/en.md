---
id: m2-clean-it
lang: en
title: "Clean it"
minutes: 210
outcomes:
  - "Apply cleaning rules in code."
  - "Standardise labels and dates."
  - "Remove invalid and duplicate rows with a record."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Make it usable

Clean the Freetown export so it matches our standard format.

## Concept

**Rules** (decide and write them before coding):
1. Remove exact duplicate rows: `df = df.drop_duplicates()`.
2. Standardise office: trim spaces, fix case, map variants: `df["office"] = df["office"].str.strip().str.title().replace({"Fre-Town": "Freetown", "Nrb": "Nairobi"})`.
3. Dates to ISO: `pd.to_datetime(df["date"], format="mixed", dayfirst=True).dt.strftime("%Y-%m-%d")`; check a few by hand.
4. Remove rows with impossible values (weight_kg below 0) and **record how many**; do not invent replacements.
5. Keep legitimate blanks (unrated) as blanks.

Never overwrite the original file: write a new one, and keep the code.

**Interactive:** Five rules, 416 to 389. Each rule is written down first and then run. Watch the number of rows after every step.

## Watch it done

Achieng logs: 416 rows in; 16 duplicates removed; 11 negative weights removed; 389 rows out; 13 office spellings mapped to 4.

## Lab

1. Write `DATA/D6/deliveries-clean.csv` with the same columns: no duplicates, no negative weights, ISO dates, offices exactly Freetown, Accra, Lagos or Nairobi.
2. Run `lil-check da-d6-m2`.

## Your variation

Write a test in your script that fails if any office is not one of the four standard names.

## Check

Answer the questions in this Mission's check.

## Workplace note

Clean, documented data is what makes every later analysis trustworthy.
