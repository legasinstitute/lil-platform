---
id: m1-profiling-messy-data
lang: en
title: "Profiling messy data"
minutes: 180
outcomes:
  - "Profile a dataset before cleaning."
  - "Find duplicates, blanks, invalid values and inconsistent labels."
  - "Quantify each problem."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** The export from the old system

The Freetown office sent an export from its old system (`deliveries-messy.csv`). Before we clean anything, measure what is wrong. Answer `questions.md`.

## Concept

**Profile first, clean second.** For each column: type, count of blanks, distinct values, minimum and maximum, odd patterns.

pandas: `df.shape`, `df.duplicated().sum()`, `df.isna().sum()`, `df["office"].value_counts(dropna=False)`, `df["weight_kg"].describe()`, `(df["weight_kg"] < 0).sum()`.
Calc: COUNTBLANK, a pivot of office values, sort by weight, Data > More Filters > Standard Filter > No duplications.

Typical problems: exact duplicate rows, the same label spelled many ways ("Freetown", "freetown", "FREETOWN ", "Fre-town"), dates in different formats (28/01/2027), impossible values (negative weights), missing values that are legitimate (unrated) versus errors.

**Interactive:** Profile every column. 416 rows from Freetown. Do not repair anything yet. First find out how ill the patient is.

## Watch it done

Achieng runs `value_counts()` on office and finds thirteen spellings for four offices.

## Lab

1. Run `lil-check seed da-d6`. Profile `DATA/D6/deliveries-messy.csv`.
2. Write `DATA/D6/profile-answers.csv` (`question,answer`) for q1 to q5.
3. Run `lil-check da-d6-m1`.

## Your variation

Which problem would most distort the on-time rate if left uncleaned? Explain.

## Check

Answer the questions in this Mission's check.

## Workplace note

Analysts spend much of their time on data quality; measuring it first shows professionalism.
