---
id: m2-pandas-dataframes
lang: en
title: "pandas DataFrames"
minutes: 180
outcomes:
  - "Load tabular data into a DataFrame."
  - "Select, filter, group and aggregate."
  - "Join datasets and handle types."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** The shipments table

Real data is tables, and in Python that means **pandas DataFrames**. Load KFL's shipments CSV, explore it, and answer basic questions — average delay per route, how many late per month — with grouping and aggregation. This is the everyday tool you will use in every later week.

## Concept

A **DataFrame** is a table with typed columns. Load and inspect:

```python
import pandas as pd
df = pd.read_csv("shipments.csv", parse_dates=["shipped_at"])
df.head(); df.info(); df.describe()         # peek, types, summary
```

**Select/filter**: `df["delay_hours"]`, `df[df["delay_hours"] > 3]`. **Group and aggregate** (the workhorse):

```python
df.groupby("route")["delay_hours"].mean().sort_values(ascending=False)
df.groupby(df["shipped_at"].dt.to_period("M")).size()   # count per month
```

**Join** tables with `merge` (like SQL joins). **Types matter**: parse dates as dates, categories as categories; wrong types cause silent wrong answers. pandas is the bridge between raw data and models — every model's input starts as a DataFrame.

## Watch it done

Achieng loads the shipments CSV, checks `info()` (spots a date column read as text, fixes it), and answers questions with `groupby`: mean delay per route (Bo-Kenema worst), late count per month (rising). She merges a routes table to add distances. A few lines replace what was a painful spreadsheet job.

## Lab

1. Load the KFL shipments data into a DataFrame; inspect with `head`/`info`/`describe`; fix any wrong column types (dates, categories).
2. Answer at least four questions with filtering and `groupby`/aggregation (e.g. mean delay per route, late share per month, busiest route, worst day).
3. Merge in a second table (routes or customers) and answer one question that needs the join.
4. Commit the notebook with explained results.

## Your variation

Find and report data-quality issues in the dataset (missing values, impossible delays, duplicate ids) with the pandas calls that reveal them — the first thing to do with any new dataset.

## Workplace note

pandas is the daily language of data science. Being able to load, type, filter, group and join real tables fluently is what lets you go from a CSV to an answer — and it is exactly what interviews and the job test first.
