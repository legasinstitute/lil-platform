---
id: m1-classification-basics
lang: en
title: "Classification basics"
minutes: 180
outcomes:
  - "Train a classifier to predict a category."
  - "Read predicted probabilities and thresholds."
  - "Handle the problem as late / not-late."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Predict late / not-late

The business wants a yes/no warning: will this shipment be **late**? That is **classification**. Build one (logistic regression to start), and understand that it outputs a **probability** you turn into a decision with a **threshold** — a choice with real consequences.

## Concept

**Classification** predicts a category (here, late vs on-time). **Logistic regression** is the simple baseline; it outputs a **probability** of "late":

```python
from sklearn.linear_model import LogisticRegression
y = (df["delay_hours"] > 3).astype(int)         # the target, from your definition
clf = LogisticRegression(max_iter=1000).fit(X_train, y_train)
proba = clf.predict_proba(X_test)[:, 1]         # P(late)
pred  = (proba >= 0.5).astype(int)              # threshold -> decision
```

The **threshold** (default 0.5) converts probability to a decision, and it is a **business choice**: a low threshold warns about more shipments (catches more late ones but more false alarms); a high threshold warns about fewer. There is no "correct" threshold without knowing the cost of a missed-late vs a false-alarm. Also mind **class imbalance** (few late): the model can lazily predict "on time" always — why accuracy misleads (next module).

## Watch it done

Achieng builds the late/not target from her definition, fits logistic regression, and looks at probabilities — not just 0/1. She shows that moving the threshold from 0.5 to 0.3 catches more late shipments but raises false alarms, and explains the trade-off is the dispatcher's call, not a technical default.

## Lab

1. Build the binary target (late vs not) from your week-3 definition. Split train/test.
2. Fit `LogisticRegression`; get predicted **probabilities**, not just labels.
3. Show how two thresholds (e.g. 0.5 and 0.3) change which shipments are flagged; describe the trade-off in business terms.
4. Commit the notebook with the probability/threshold discussion.

## Your variation

Report the class balance (share late). Fit a "dummy" classifier that always predicts the majority class and note its accuracy — setting up why accuracy alone is the wrong metric here.

## Workplace note

Understanding that a classifier outputs probabilities and that the decision threshold is a business trade-off — not a technical default — is what lets you build ML that fits a real decision. Beginners ship 0.5 blindly; professionals set the threshold to the cost of being wrong.
