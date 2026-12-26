---
id: m1-linear-algebra-intuition
lang: en
title: "Linear algebra you'll use"
minutes: 180
outcomes:
  - "Read vectors and matrices as data and operations."
  - "Understand dot products and matrix multiplication."
  - "Connect the maths to what models do."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Just enough maths — the useful part

You do not need a maths degree, but you need the intuition behind what models compute. Learn the linear algebra that actually shows up: data as vectors and matrices, and the dot product / matrix multiply that every linear model and neural network runs on. We keep it concrete and in NumPy.

## Concept

A **vector** is a list of numbers — one shipment's features `[distance, weight, is_urgent]`. A **matrix** is a table of them — your whole dataset (rows = shipments, columns = features). ML is mostly operations on these.

The **dot product** multiplies two vectors elementwise and sums — it is exactly how a linear model combines features with weights to make a prediction:

```python
features = np.array([120, 8, 1])          # distance, weight, urgent
weights  = np.array([0.05, 0.3, 2.0])     # learned importance of each
prediction = features @ weights + bias    # dot product + offset  -> a number
```

**Matrix multiplication** does this for the whole dataset at once (`X @ weights`), producing a prediction per row — why ML uses matrices and GPUs. You do not derive it by hand; you understand that *a prediction is a weighted sum of features*, and training is finding the weights. That one idea demystifies linear/logistic regression and the layers of a neural network.

## Watch it done

Achieng builds a feature matrix `X` (three shipments x three features) and a weight vector, computes `X @ w + b` to get three predictions in one line, and explains: each prediction is that shipment's features times the learned weights. She nudges a weight and watches predictions change — "training" is just finding the weights that make predictions match reality.

## Lab

1. Build a small feature matrix `X` for several shipments (rows) and features (columns) in NumPy.
2. Pick weights by hand; compute predictions with the dot product / `X @ w + b`. Explain what each weight means.
3. Change a weight and describe how predictions move; relate it to "a model learns the weights".
4. Commit the notebook with your explanations.

## Your variation

Standardise your features (subtract mean, divide by standard deviation) and show why features on very different scales (distance in km vs urgent 0/1) make raw weights hard to compare — a preview of why scaling matters for models.

## Workplace note

You do not need heavy maths to do real ML, but you do need the intuition that a prediction is a weighted combination of features and training finds the weights. Data scientists who grasp this read models clearly; those who do not treat ML as magic and misuse it.
