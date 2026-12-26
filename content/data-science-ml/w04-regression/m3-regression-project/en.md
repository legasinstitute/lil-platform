---
id: m3-regression-project
lang: en
title: "Project: a delay predictor (regression)"
minutes: 180
outcomes:
  - "Build an honest end-to-end regression."
  - "Document the pipeline and its limits."
  - "Report performance a manager can trust."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Ship me an honest delay-hours predictor

Build the regression end to end: from your clean data to a model that predicts delay hours, evaluated honestly, with the pipeline and its limits documented. I want the real MAE and an honest account of when to trust it and when not. Portfolio piece.

## Concept

An honest end-to-end regression is a **pipeline** plus a **report**:

- **Pipeline**: feature selection/engineering → preprocessing (scaling/encoding) → model → evaluation. Use scikit-learn's `Pipeline` so preprocessing is fit on train only (no leakage) and the whole thing is reproducible.
- **Honest evaluation**: cross-validated and a final held-out test MAE/RMSE/R², against the baseline; residual analysis (where is it most wrong? on long routes? on outliers?).
- **Report (`MODEL-CARD.md`)**: what it predicts, the data, the features, the metrics, where it works and fails, known limits and risks (leakage checked, groups under-represented), and how it should/should not be used.

The deliverable is not just a model but a trustworthy, documented one with its error characterised — the difference between a demo and something a business can use.

## Watch it done

Achieng builds a `Pipeline` (encode route/month, scale numerics, random-forest regressor), cross-validates (MAE ~1.3h), checks the final test set, and analyses residuals (worst on rural and extreme-weather cases). Her model card states the MAE, that it is unreliable for rare long rural routes, that leakage was checked, and that it should support — not replace — the dispatcher's judgement.

## Lab

1. Build a scikit-learn `Pipeline`: preprocessing (encode/scale) + a regressor; fit on train only.
2. Evaluate honestly: cross-validated and final-test MAE/RMSE/R² vs baseline; a short residual analysis (where it is most wrong).
3. Write `MODEL-CARD.md`: purpose, data, features, metrics, where it works/fails, limits/risks, intended use.
4. Commit the notebook, pipeline and model card.

## Your variation

Save the fitted pipeline to disk (`joblib`) and write a two-line script that loads it and predicts for one new shipment — the first step toward deployment (week 12).

## Workplace note

An end-to-end, leakage-safe pipeline with cross-validated metrics and an honest model card is what "a model" really means on a professional team. Characterising where a model fails, not just its headline metric, is what lets a business use it safely — and is exactly what responsible ML looks like.
