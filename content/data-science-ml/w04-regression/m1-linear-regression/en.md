---
id: m1-linear-regression
lang: en
title: "Linear regression"
minutes: 180
outcomes:
  - "Train a linear regression model with scikit-learn."
  - "Interpret coefficients and predictions."
  - "Split data into train and test sets."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Predict delay hours

First model: predict a shipment's **delay in hours** from its features (distance, weight, urgent). Use linear regression — the simplest useful model — train it properly on a training set, and test it on data it has never seen. Start simple; you cannot beat a baseline you never measured.

## Concept

**Regression** predicts a number. **Linear regression** predicts a weighted sum of features (the dot product from week 2) — scikit-learn finds the weights:

```python
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

X = df[["distance_km", "weight_kg", "urgent"]]; y = df["delay_hours"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
model = LinearRegression().fit(X_train, y_train)
model.coef_, model.intercept_          # the learned weights
preds = model.predict(X_test)
```

**Train/test split** is non-negotiable: fit on the training set, judge on the **held-out test set** the model never saw — otherwise you measure memorisation, not prediction. **Interpret**: each coefficient is "hours of delay per unit of that feature, holding others fixed" (e.g. +0.04 h per km). Always compare against a **baseline** (e.g. predict the mean delay for everyone) — a model that cannot beat the mean is worthless.

## Watch it done

Achieng splits the data, fits `LinearRegression`, and reads the coefficients: +0.04 h/km, +0.3 h/kg, urgent -2 h. She predicts on the test set and compares error against a mean-baseline — the model beats it, modestly. She resists reading the coefficients as causal and notes the linear assumption may be too simple (next modules).

## Lab

1. Choose features and the numeric target (delay hours) from your clean data. Split into train/test (`random_state` fixed).
2. Fit `LinearRegression`; report the coefficients and interpret two of them in plain words.
3. Predict on the test set; compare error against a mean-prediction baseline.
4. Commit the notebook with interpretation and the baseline comparison.

## Your variation

Add a clearly irrelevant random feature and refit; show that its coefficient is near zero (or not!) and discuss what that tells you about reading coefficients — a lesson in not over-interpreting.

## Workplace note

Linear regression, a proper train/test split, and comparison to a baseline are the foundation of all supervised ML. A data scientist who always holds out test data and always beats a baseline before celebrating avoids the most common self-deception in the field.
