---
id: m1-analysis-and-dashboard
lang: en
title: "Analysis and dashboard"
minutes: 900
outcomes:
  - "Run a complete analysis end to end."
  - "Compute KPIs reproducibly."
  - "Build charts that answer the managers' questions."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Your analysis

Read `DATA/CAP/brief.md`. You run the half-year delivery performance analysis on your own: KPIs, charts, and the code that produces them.

## Concept

Bring it all together:
- **Plan** (D1): question, metrics, method.
- **Data** (D3 to D6): load deliveries, customers and drivers; check quality; join carefully.
- **KPIs**: `deliveries` (all), `revenue_usd` (sum of fee_usd), `on_time_rate_pct` (delivered only, 1 decimal), `avg_rating` (rated only, 2 decimals), `returned` (count).
- **Analysis** (D7): where and why are deliveries late? Office, route, driver patterns; test ideas with numbers, not hunches.
- **Charts** (D8): at least three that answer the questions.
Keep everything in one script or notebook that runs from the raw files.

**Interactive:** From raw files to findings. Five stations and one command. If a number changes, you run it again and type nothing.

## Watch it done

Achieng's tip: "Write kpis.csv from code, never by hand. If a number changes, rerun, don't retype."

## Lab

1. Run `lil-check seed da-cap` and read the brief.
2. Write `DATA/CAP/kpis.csv` (`metric,value`) with the five KPIs, produced by your code.
3. Save three or more charts in `DATA/CAP/charts/` and your script or notebook in `DATA/CAP/`.
4. Run `lil-check da-cap-m1`.

## Your variation

Add one diagnostic finding the managers did not ask for but should know.

## Check

Answer the questions in this Mission's check.

## Workplace note

This is the analysis you will show employers: keep the code tidy and the charts clear.
