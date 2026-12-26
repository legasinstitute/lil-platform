---
id: m3-classification-project
lang: en
title: "Project: the late-shipment classifier"
minutes: 180
outcomes:
  - "Build an honest end-to-end classifier."
  - "Choose and justify the operating point."
  - "Document it as a model card."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** The late-shipment warning model

Build the classifier end to end: clean data to a late/not model, evaluated with honest metrics, with a justified operating threshold and a model card. This is the model the warning service (week 12) will serve. Portfolio piece.

## Concept

End to end, honestly:

- **Pipeline**: preprocess (encode/scale) + classifier (start logistic regression; try a tree-based model like `RandomForestClassifier` or gradient boosting), fit on train only.
- **Tune** a little (a few hyperparameters via cross-validated search), without touching the final test set.
- **Evaluate** on the held-out test set: confusion matrix, precision/recall/F1, PR-AUC — not accuracy. Compare to baseline and across models fairly (cross-validation).
- **Operating point**: pick the threshold from the business cost (favour recall for missed lates), and state the resulting precision/recall.
- **Model card**: purpose, data, features, metrics at the chosen operating point, where it fails, limits/risks (imbalance, leakage checked, groups), intended use (warn, not auto-cancel).

The deliverable is a trustworthy, documented classifier with its operating point justified — ready to serve.

## Watch it done

Achieng compares logistic regression and a random forest by PR-AUC via cross-validation (forest wins), tunes it lightly, and evaluates on the final test set: at her chosen threshold, recall 0.72, precision 0.41 — catches most lates, some false alarms, which she argues is right for a warning. Her model card states all this and that it must support, not replace, the dispatcher.

## Lab

1. Build a classification `Pipeline`; compare at least two models fairly (cross-validated PR-AUC/F1); pick one and tune lightly without touching the test set.
2. Evaluate on the held-out test set with the honest metrics; choose and justify the operating threshold from business cost.
3. Write `MODEL-CARD.md`: purpose, data, features, metrics at the operating point, failures, limits/risks, intended use.
4. Commit the notebook, pipeline and model card.

## Your variation

Save the fitted pipeline (`joblib`) and write a tiny function that takes one shipment's features and returns the late probability and the warn/don't-warn decision at your threshold — the core the service will call in week 12.

## Workplace note

A leakage-safe classifier, compared fairly, evaluated with truthful metrics, and shipped with a justified operating point and model card, is professional classification. Choosing the operating point from the cost of real errors — and documenting intended use — is what makes an ML warning system safe to act on.
