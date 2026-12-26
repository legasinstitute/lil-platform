---
id: m2-forecasting-project
lang: en
title: "Project: a delay forecast"
minutes: 180
outcomes:
  - "Build and evaluate a time-series forecast."
  - "Use a proper backtest, not a random split."
  - "Report forecast uncertainty."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Forecast next week's delays per route

Ops wants a weekly forecast of average delay per route to plan staffing. Build a forecasting model, evaluate it with a proper **backtest** (predicting periods it never saw, in time order), and report the error honestly — with the uncertainty, because a forecast without a confidence range is a guess. Portfolio piece.

## Concept

**Forecasting** predicts future values of a time series. Approaches, simplest first:

- **Baselines you must beat**: "same as last week" (naive) and "seasonal naive" (same week last year). Many fancy models fail to beat these — always compare.
- **Simple models**: moving-average / exponential smoothing; **ARIMA/SARIMA** for trend+seasonality; or a regression on lagged + calendar features (a strong, flexible option).

**Evaluation = backtesting** (time-series cross-validation): train on data up to time t, predict t+1, roll forward — never a random split. Report error (MAE/RMSE) **per step ahead** and against the baselines. **Uncertainty**: give a prediction interval (e.g. via the model or residual spread), because ops needs "12±3 hours", not a false-precise point.

## Watch it done

Achieng builds a lag+calendar regression and a seasonal-naive baseline, backtests both rolling weekly over the last 6 months: her model beats naive by ~20% MAE — real but modest. She reports MAE per route with a prediction interval, and is honest that rare rural routes are barely forecastable from the data.

## Lab

1. Build a forecast of weekly average delay (per route, or overall): at least one baseline (naive/seasonal-naive) and one model (lag+calendar regression, or ARIMA/smoothing).
2. Evaluate by **backtesting** (rolling, time-ordered); report MAE/RMSE vs the baseline. No random split.
3. Report uncertainty (a prediction interval or residual spread); state where the forecast is unreliable.
4. Write a short `FORECAST.md` and commit the notebook.

## Your variation

Show what happens if you (wrongly) evaluate with a random shuffle split instead of a backtest — the error looks smaller — and explain why that number is a lie.

## Workplace note

A forecast evaluated by honest backtesting, compared to naive baselines, and reported with uncertainty is a trustworthy forecast. The discipline of "beat the naive baseline, backtest in time order, show the range" is what keeps forecasting from being confident fiction.
