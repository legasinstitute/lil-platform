---
id: m2-evaluating-regression
lang: en
title: "Evaluating and improving regression"
minutes: 180
outcomes:
  - "Measure regression error with proper metrics."
  - "Diagnose underfitting and overfitting."
  - "Improve with better features and models."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Is the delay model any good, and can we do better?

A model that predicts is not the same as a model that predicts *well*. Measure its error honestly, diagnose whether it is too simple or too complex, and improve it — with better features or a more flexible model — without fooling yourself. Honest evaluation is the heart of this course.

## Concept

**Regression metrics** (on the test set): **MAE** (mean absolute error — average hours off, easy to explain), **RMSE** (penalises big misses more), and **R²** (share of variance explained; compare to the baseline's 0). Report MAE in the units people understand ("on average 1.8 hours off").

**Underfitting vs overfitting**: compare train and test error. *Underfit* — both high (model too simple, missing the pattern). *Overfit* — train low, test high (model memorised the training data, won't generalise). The gap between train and test error is the tell.

**Improve**: add informative features (route, month, interactions), try a more flexible model (a tree-based regressor like `RandomForestRegressor` captures non-linearities linear regression cannot), and **use cross-validation** (`cross_val_score`) for a stable estimate rather than one lucky split. Always keep a final untouched test set for the last honest check.

## Watch it done

Achieng reports the linear model: MAE 2.1h, R² 0.25 — better than baseline but weak, and train≈test (underfitting: too simple). She adds route and month features and tries a random forest: MAE drops to 1.3h, R² 0.55, but train error is much lower than test — some overfitting, which she tempers. Cross-validation confirms the gain is real, not a lucky split.

## Lab

1. Evaluate your regression on the test set with MAE, RMSE and R²; explain MAE in plain units.
2. Compare train vs test error; diagnose underfitting/overfitting.
3. Improve: add informative features and/or try a `RandomForestRegressor`; use cross-validation to confirm the improvement is real. Keep a final test set untouched.
4. Commit the notebook with before/after metrics and your diagnosis.

## Your variation

Deliberately overfit (a very flexible model on few features/rows) and show the train-error-near-zero, test-error-high signature — then explain how you would detect it if you had not caused it on purpose.

## Workplace note

Measuring error in honest, explainable units, diagnosing over/underfitting from the train-test gap, and confirming gains with cross-validation is the craft that separates real improvement from self-deception. It is the single most important skill in applied ML.
