---
id: m1-honest-evaluation
lang: en
title: "Honest evaluation"
minutes: 180
outcomes:
  - "Design an evaluation that does not fool you."
  - "Use cross-validation and a held-out test set correctly."
  - "Detect leakage and overfitting."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** How we avoid fooling ourselves

The biggest risk in ML is not a bad model — it is a model that looks great and is secretly broken. Set up evaluation that cannot fool you: correct train/validation/test discipline, cross-validation, and active leakage-hunting. Everything we ship rests on this.

## Concept

Honest evaluation is a **protocol**, not a metric:

- **Three-way split**: train (fit), **validation** (tune/choose), **test** (touch once, at the end, for the honest estimate). If you tune on the test set, its number is a lie.
- **Cross-validation** for a stable estimate on the train/validation data; keep the final test set sealed.
- **Match the split to the data**: time-based for time series (week 7); **grouped** split when rows share an entity (all of one customer's shipments in the same fold) — otherwise the model "remembers" the entity (leakage).
- **Hunt leakage**: a suspiciously high score is a red flag. Check for features unknowable at prediction time, target info sneaking into features, and preprocessing fit on all data instead of train only.
- **Compare to baselines** and report **uncertainty** (CV score spread), not a single number.

The mindset: assume your great result is wrong until you have ruled out leakage and confirmed it on sealed test data.

## Watch it done

Achieng sets train/val/test, uses grouped CV (by customer) because one customer's shipments are similar, and investigates a 0.98 F1 that looked too good — a feature derived from the delivery record (leakage). Removing it drops the score to an honest 0.74. She reports CV spread, not a point, and seals the test set until the very end.

## Lab

1. Set up a correct train/validation/test protocol for your classifier; use cross-validation with the right split type (grouped and/or time-based as appropriate).
2. Hunt for leakage: investigate any suspiciously high score; check features and preprocessing; fix what you find.
3. Report CV mean±spread and a single sealed-test result vs baseline.
4. Commit the notebook with your protocol and any leak you caught.

## Your variation

Create a subtle leak (fit the scaler on all data, or a near-target feature), show the inflated score, then fix it with train-only preprocessing — proving you can both cause and catch the most common mistake in ML.

## Workplace note

A rigorous evaluation protocol — sealed test set, right split type, active leakage-hunting, uncertainty reported — is what separates results you can bet the business on from self-deception. "I assume my great score is a leak until proven otherwise" is the most valuable instinct a data scientist has.
