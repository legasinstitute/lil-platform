---
id: m1-building-features
lang: en
title: "Building better features"
minutes: 180
outcomes:
  - "Create features that help models learn."
  - "Encode categories and handle dates."
  - "Scale and transform appropriately."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Better features beat fancier models

The delay model plateaued. Usually the win is not a fancier algorithm but **better features** — turning raw fields into signals the model can use. Engineer features for the shipment data: encode categories, extract from dates, build ratios and domain signals — and measure the lift.

## Concept

**Feature engineering** creates inputs that expose the signal:

- **Categoricals**: models need numbers. **One-hot encode** low-cardinality categories (route, city); for high-cardinality, consider target/frequency encoding (carefully, to avoid leakage).
- **Dates**: extract day-of-week, month, is-weekend, is-rainy-season — the real signal in a timestamp (seasonality from week 7).
- **Domain features**: ratios and combinations experts know matter (weight-per-distance, is-long-rural, prior-delays-on-this-route — lagged, leakage-safe).
- **Transform**: log-transform skewed features; scale for distance-based models.
- **Avoid leakage**: never build a feature from information unavailable at prediction time (the actual delivery time), and fit encoders/scalers on **train only** (use a `Pipeline`/`ColumnTransformer`).

Measure each change: does test performance actually improve (cross-validated)? Keep features that help; drop those that do not. Domain knowledge + honest measurement is the craft.

## Watch it done

Achieng one-hot-encodes route, extracts month and is-rainy-season from the date, adds weight-per-km and a leakage-safe "route's late-rate last month", all inside a `ColumnTransformer` fit on train only. Cross-validated F1 jumps more than any model swap did. She drops two engineered features that did not help, keeping the set lean.

## Lab

1. Engineer features for your delay model: encode categoricals (one-hot), extract date features, add at least two domain features (leakage-safe), transform/scale as needed — all inside a `ColumnTransformer`/`Pipeline` fit on train only.
2. Measure the lift with cross-validation vs your previous feature set; keep what helps, drop what does not.
3. Confirm no leakage (no future information; encoders fit on train only).
4. Commit the notebook with before/after scores.

## Your variation

Create one tempting but **leaky** feature on purpose (e.g. using the delivery timestamp), show the suspiciously great score it gives, then remove it and explain how you would have caught the leak in review.

## Workplace note

Thoughtful, leakage-safe feature engineering, measured honestly, usually beats reaching for a fancier model — and it is where domain knowledge turns into model performance. Fitting all transforms on train only (via a pipeline) is the discipline that keeps the gains real.
