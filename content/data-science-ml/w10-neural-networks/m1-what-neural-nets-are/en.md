---
id: m1-what-neural-nets-are
lang: en
title: "What neural networks are"
minutes: 180
outcomes:
  - "Explain a neural network as layered weighted sums."
  - "Train a small network and read its behaviour."
  - "Know when a neural net is and is not the right tool."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Demystify neural networks

Everyone talks about neural networks; few on the team know what they actually are. Learn the real idea — stacked weighted sums with non-linearities, trained by adjusting weights — and train a small one. Just as important: learn when a neural net is overkill and a simpler model wins.

## Concept

A **neural network** is layers of the weighted-sum-plus-offset you already know (week 2), each followed by a **non-linear activation** (like ReLU) so the network can model curves, not just straight lines:

```
input features -> [weighted sums + ReLU] -> [weighted sums + ReLU] -> output
```

Each layer learns features of the previous layer's output; stacking lets it learn complex patterns. **Training** uses **gradient descent + backpropagation**: make a prediction, measure the error (loss), and nudge every weight a little to reduce it — repeat over many passes (**epochs**). Key knobs: **learning rate** (step size), **epochs**, layer sizes.

Crucially: neural nets shine on **large data** and **unstructured inputs** (images, text, audio). On modest **tabular** data like KFL's shipments, a gradient-boosted tree or even logistic regression usually matches or **beats** a neural net, trains faster, and is easier to explain. The professional move is to try the simple model first and reach for a neural net only when the data and problem justify it.

## Watch it done

Achieng trains a small `MLPClassifier` (scikit-learn) on the shipment features and compares it to her week-5 random forest: similar F1, but slower and harder to explain — so for this tabular problem the tree wins. She draws the layers on the whiteboard, shows the loss falling over epochs, and explains overfitting if she trains too long.

## Lab

1. Train a small neural network (scikit-learn `MLPClassifier`/`MLPRegressor`) on your shipment data; watch the loss fall over epochs.
2. Compare its performance, training time and explainability to your best earlier (tree/logistic) model on the same split.
3. Write, in plain words, what a neural network is and when it is (and is not) the right tool — citing your comparison.
4. Commit the notebook.

## Your variation

Vary one knob (hidden layer size or epochs) and show its effect on train vs test performance — demonstrate overfitting when the network is too big / trained too long.

## Workplace note

Understanding neural nets as trainable stacked weighted sums — and knowing they are usually overkill for modest tabular data — keeps you from the common mistake of reaching for deep learning when a boosted tree would win. Matching the model to the data is the mark of a mature practitioner.
