---
id: m1-pandas-basics
lang: en
title: "pandas basics"
minutes: 210
outcomes:
  - "Load CSV data into a DataFrame."
  - "Select, filter and summarise."
  - "Save results to CSV."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Office summary in Python

Spreadsheets get slow and hard to repeat. Produce the office summary with Python and pandas so we can rerun it every month.

## Concept

Use the Python virtual environment from the setup Mission, with pandas and JupyterLab installed (`jupyter lab` opens notebooks in the browser), or VSCodium with a `.py` file.

```python
import pandas as pd
df = pd.read_csv("deliveries.csv")
df.head(); df.info(); df.describe()          # look first
lagos = df[df["office"] == "Lagos"]           # filter rows
summary = (df.groupby("office")
             .agg(deliveries=("delivery_id", "count"),
                  total_fee=("fee_usd", "sum"),
                  avg_rating=("rating", "mean"))  # NaN ratings are skipped
             .round(2)
             .reset_index())
summary.to_csv("office_summary.csv", index=False)
```
Blank cells become `NaN` (missing) and `mean()` ignores them, which matches KFL's rating definition.

**Interactive:** Read, look, group, save. Twelve lines of Python do what took you an afternoon in the spreadsheet, and they do it again tomorrow.

## Watch it done

Achieng runs `df.info()` and sees `rating` has fewer non-null values than other columns: the unrated deliveries. Her summary matches the spreadsheet totals.

## Lab

1. Run `lil-check seed da-d5`. Work in `DATA/D5/` with a notebook or script.
2. Create `DATA/D5/office_summary.csv` with columns `office,deliveries,total_fee,avg_rating` (2 decimals). Save your `.py` or `.ipynb` in the same folder.
3. Run `lil-check da-d5-m1`.

## Your variation

Add a column `returned` to the summary (count of returned deliveries per office).

## Check

Answer the questions in this Mission's check.

## Workplace note

pandas is the standard tool for repeatable analysis; it is in most analyst job adverts.
