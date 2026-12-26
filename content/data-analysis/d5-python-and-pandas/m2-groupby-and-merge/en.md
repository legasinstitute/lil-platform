---
id: m2-groupby-and-merge
lang: en
title: "groupby and merge"
minutes: 210
outcomes:
  - "Create calculated columns."
  - "Aggregate by group."
  - "Merge tables safely."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Driver performance

Managers want each driver's on-time rate with their name. Build it in pandas.

## Concept

```python
df = pd.read_csv("deliveries.csv")
drivers = pd.read_csv("drivers.csv")
dl = df[df["status"] == "delivered"].copy()
dl["on_time"] = dl["actual_hours"] <= dl["promised_hours"]
perf = (dl.groupby("driver_id")
          .agg(deliveries=("delivery_id", "count"), on_time_rate=("on_time", "mean"))
          .reset_index()
          .merge(drivers[["driver_id", "name"]], on="driver_id", how="left", validate="one_to_one"))
perf["on_time_rate"] = perf["on_time_rate"].round(3)
```
`merge(..., validate=...)` raises an error if keys are not unique, catching join mistakes early (D3). Check `len()` before and after.

**Interactive:** merge, with a guard. The performance table knows only D09 and D22. Fetch the names without losing or doubling a driver.

## Watch it done

Achieng notices drivers whose IDs end in 3 are late far more often and notes it for the diagnostic work.

## Lab

1. Create `DATA/D5/driver_performance.csv` with columns `driver_id,name,deliveries,on_time_rate` (delivered only; rate 0-1 with 3 decimals).
2. Run `lil-check da-d5-m2`.

## Your variation

Which three drivers have the lowest on-time rate? What would you check before raising it with their manager?

## Check

Answer the questions in this Mission's check.

## Workplace note

Combining tables correctly is where many analyses go wrong; careful merges build trust.
