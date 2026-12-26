---
id: m1-time-series-basics
lang: en
title: "Working with time series"
minutes: 180
outcomes:
  - "Handle time-indexed data and resampling."
  - "Spot trend, seasonality and autocorrelation."
  - "Avoid leakage with time-ordered data."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Delays over time

Shipment delays are a **time series** — they rise and fall with the week, the month, the rains. Learn to handle time-indexed data: resample it, see trend and seasonality, and — critically — respect time order so you never train on the future. This matters for forecasting and for any model using dated data.

## Concept

A **time series** is values indexed by time. In pandas, use a datetime index:

```python
s = df.set_index("date")["delay_hours"].sort_index()
daily = s.resample("D").mean()            # resample to a regular frequency
weekly = s.resample("W").mean()
rolling = daily.rolling(7).mean()         # smooth to see trend
```

Look for **trend** (long-term direction), **seasonality** (repeating patterns — weekly, monthly, rainy season), and **autocorrelation** (today relates to yesterday). Decompose with `seasonal_decompose` to separate trend/seasonal/residual.

**The golden rule: respect time order.** You must never use future information to predict the past. That means: split by **time** (train on earlier, test on later), never shuffle; and engineer only **lagged/past** features (last week's average), never anything from the future. A random train/test split on time-series data is **leakage** that makes a model look great and fail live.

## Watch it done

Achieng resamples delays to daily and weekly, plots a 7-day rolling mean (clear upward trend), and decomposes to reveal a weekly seasonality (Mondays worst) and a rainy-season bump. She splits train = first 15 months, test = last 3 — by time, not randomly — and explains why a shuffled split would cheat.

## Lab

1. Put delays on a datetime index; resample to daily and weekly; plot with a rolling mean to show trend.
2. Identify seasonality (weekly/monthly) and show autocorrelation (e.g. `pandas.plotting.autocorrelation_plot` or a lag scatter).
3. Make a **time-based** train/test split (earlier vs later) and explain why a random split would be leakage here.
4. Commit the notebook with findings.

## Your variation

Build one lagged feature (last week's mean delay per route) correctly — using only past data for each point — and explain how getting the time window wrong would leak the future.

## Workplace note

Respecting time order — splitting by time and using only past features — is the rule that separates a real forecasting model from one that cheats and collapses in production. Spotting trend and seasonality, and never letting the future leak backward, is the core discipline of time-series work.
