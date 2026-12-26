---
id: m2-classification-metrics
lang: en
title: "Classification metrics that tell the truth"
minutes: 180
outcomes:
  - "Use precision, recall, F1 and the confusion matrix."
  - "Choose metrics for imbalanced problems."
  - "Pick a threshold from a cost trade-off."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Don't let accuracy lie to us

Our late-shipment data is imbalanced — most are on time — so accuracy is useless (predict "on time" always = 93% accurate, 0 lates caught). Evaluate the classifier with metrics that tell the truth, and choose the threshold from the real cost of each kind of mistake.

## Concept

The **confusion matrix** counts the four outcomes: true positives (late, predicted late), false positives (on time, flagged — a false alarm), false negatives (late, missed — the dangerous one), true negatives.

- **Precision** = of those flagged late, how many really were = TP / (TP+FP). High precision = few false alarms.
- **Recall** (sensitivity) = of the truly late, how many we caught = TP / (TP+FN). High recall = few missed lates.
- **F1** = harmonic mean of precision and recall (one number when you want balance).
- **ROC-AUC / PR-AUC**: threshold-independent summaries of ranking quality; **PR-AUC** is better for rare positives.

There is a **precision-recall trade-off**: catching more late shipments (recall) means more false alarms (lower precision). The right balance depends on cost: for KFL, a **missed late** (angry customer) may cost more than a false alarm (a needless check), so favour **recall** — and set the threshold accordingly. Report the confusion matrix and these metrics, never bare accuracy, on imbalanced data.

## Watch it done

Achieng shows accuracy 93% looks great but recall is 0.15 — it misses 85% of late shipments. She reports precision/recall/F1 and the confusion matrix, then lowers the threshold to raise recall to 0.7 (accepting more false alarms), arguing a missed late costs KFL more. She uses PR-AUC to compare models fairly despite imbalance.

## Lab

1. Compute the confusion matrix and precision, recall, F1 for your classifier; contrast them with accuracy.
2. Explain, for KFL, which error (false alarm vs missed late) is costlier and therefore whether to favour precision or recall.
3. Choose a threshold that reflects that cost; show the metrics at your chosen threshold vs 0.5. Report PR-AUC.
4. Commit the notebook with the reasoning.

## Your variation

Plot the precision-recall curve and mark your chosen operating point, explaining in a sentence why you picked it — the picture makes the trade-off concrete.

## Workplace note

Using precision/recall/F1 and the confusion matrix — never bare accuracy — and choosing the threshold from the real cost of each error is the core of trustworthy classification. A data scientist who reasons from the confusion matrix to a business-appropriate operating point builds models that help rather than mislead.
