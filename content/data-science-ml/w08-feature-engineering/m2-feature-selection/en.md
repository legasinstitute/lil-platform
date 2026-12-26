---
id: m2-feature-selection
lang: en
title: "Selecting and understanding features"
minutes: 150
outcomes:
  - "Select the features that matter."
  - "Read feature importance and its caveats."
  - "Keep models simple and explainable."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Which features actually matter?

More features is not better — noise, redundancy and over-complex models hurt. Work out which features actually drive the delay model, drop the rest, and be able to tell ops *why* the model predicts a delay. A leaner, explainable model is easier to trust, serve and maintain.

## Concept

**Feature selection** keeps the informative features and drops noise/redundancy:

- **Why**: fewer features means less overfitting, faster models, easier explanation and maintenance, and no reliance on fields that may vanish.
- **How**: drop near-zero-variance and highly-correlated duplicates (from EDA); use model-based importance (tree **feature_importances_**, or **permutation importance** — more reliable); or recursive feature elimination. Re-measure performance after dropping — keep the smallest set that performs about as well.
- **Importance caveats**: importances can mislead — correlated features share credit; high importance is not causation; and importance on training data can reflect overfitting (prefer **permutation importance on the test set**).
- **Explainability**: for a given prediction, methods like SHAP show which features pushed it up/down — useful for telling ops "flagged late mainly because: long rural route + rainy season". Keep the model as simple as the problem allows.

## Watch it done

Achieng computes permutation importance on the test set: route, distance and rainy-season dominate; five features add nothing. She drops them — performance holds, the model is simpler. For one flagged shipment she shows the top contributing features, so the dispatcher understands the warning rather than obeying a black box.

## Lab

1. Assess feature importance (permutation importance on the test set preferred); identify the features that matter and the noise/redundant ones.
2. Drop the unhelpful features; confirm performance holds (cross-validated). Keep the leanest good set.
3. For one prediction, explain which features drove it (importances or SHAP) in plain language for ops.
4. Commit the notebook with the reduced feature set and the explanation.

## Your variation

Show two correlated features "sharing" importance (each looks moderate; together they dominate) and explain why reading importances naively could make you drop a feature that actually matters.

## Workplace note

A lean, well-understood feature set and the ability to explain a prediction are what make a model trustworthy, maintainable and acceptable to the people who must act on it. Knowing the caveats of feature importance — correlation, non-causation, overfitting — keeps you from drawing false conclusions from it.
