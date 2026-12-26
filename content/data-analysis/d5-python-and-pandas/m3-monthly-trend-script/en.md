---
id: m3-monthly-trend-script
lang: en
title: "Monthly trend script (module proof)"
minutes: 240
outcomes:
  - "Write a reusable analysis script."
  - "Work with dates in pandas."
  - "Document how to run it."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Run it every month

Write a script that produces the monthly trend and a README so anyone on the team can run it. This is your module proof.

## Concept

```python
df["date"] = pd.to_datetime(df["date"])
df["month"] = df["date"].dt.strftime("%Y-%m")
trend = (df.groupby("month")
           .agg(deliveries=("delivery_id", "count"), revenue=("fee_usd", "sum"))
           .round(2).reset_index())
```
**Reusable scripts**: put file names at the top as variables, no hard-coded personal paths, print a short summary, write outputs to files. Keep it in version control (Git, from Computing Core) if you have it.

**README** sections: Purpose, How to run (commands), Inputs, Outputs.

**Interactive:** A tidy script. In July somebody else has to run it. See what makes the difference between a script and a pile of cells.

## Watch it done

Achieng's script prints "6 months, 3,000 deliveries" at the end, a quick check that nothing was lost.

## Lab: module proof

1. Create `DATA/D5/monthly_trend.csv` with columns `month,deliveries,revenue` (month as YYYY-MM) from a script saved in `DATA/D5/`.
2. Write `DATA/D5/README.md` (120+ words) with sections Purpose, How to run, Inputs, Outputs.
3. Run `lil-check da-d5-m3`, then submit for tutor review.

## Your variation

Ask a classmate to run your script from your README alone. What did they get stuck on?

## Check

Answer the questions in this Mission's check.

## Workplace note

Reproducible scripts are what turn a one-off analysis into a team asset.
