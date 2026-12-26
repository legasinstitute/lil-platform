---
id: m2-a-neural-net-for-images
lang: en
title: "A neural network for images"
minutes: 180
outcomes:
  - "Train a neural net on a simple image task."
  - "Understand why nets excel on unstructured data."
  - "Use a pretrained model via transfer learning."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Where neural nets really shine

Neural nets earn their reputation on **unstructured data** — images, text, audio — where there are no neat columns. Train one on a simple image task (e.g. classifying proof-of-delivery photos as clear vs blurry, or a standard digits dataset) so you see where deep learning genuinely wins, and meet **transfer learning**, how it is done in practice.

## Concept

On images, raw pixels have no tabular structure, but a neural net (specifically a **convolutional** net) learns useful visual features layer by layer — edges, then shapes, then objects. You rarely train one from scratch: you use **transfer learning** — take a model pretrained on millions of images and fine-tune it (or just use its features) on your small dataset. This gives strong results from little data and modest compute, which suits our setting.

Conceptually the training is the same (loss, gradient descent, epochs); the wins come from the architecture suiting the data and from reusing a pretrained model. **Cost awareness**: deep learning can be compute-hungry; on cheap hardware prefer small/pretrained models, small images, and few epochs — and know that for many tasks a classical method is still enough. This module is to *understand* the idea with a small, runnable example, not to become a deep-learning specialist (that is a later path).

## Watch it done

Achieng uses a standard small image dataset (or a tiny set of clear/blurry delivery photos) and a small or pretrained model to classify them, reaching good accuracy quickly with transfer learning. She shows that the same features-and-weights idea scales, and notes the compute cost and that she would not use this for the tabular delay task.

## Lab

1. Train a small neural net on a simple image classification task (a standard dataset like digits/Fashion-MNIST, or clear-vs-blurry delivery photos). Keep it small and runnable on modest hardware.
2. Use a pretrained model via **transfer learning** for a small custom task if you can; otherwise explain how transfer learning would improve results.
3. Report accuracy and the compute/time cost; note where this approach fits and where it does not.
4. Commit the notebook.

## Your variation

Reduce the training set drastically and show how transfer learning (a pretrained model) still does well where training from scratch would fail — the practical reason transfer learning matters.

## Workplace note

Seeing neural nets win on images — and using transfer learning to get there with little data and compute — shows you where deep learning genuinely belongs, and that you do not train from scratch in practice. Knowing its compute cost and when a classical method still suffices keeps you from expensive overkill.
