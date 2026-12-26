---
id: m1-text-as-data
lang: en
title: "Text as data"
minutes: 180
outcomes:
  - "Turn text into features a model can use."
  - "Classify text (e.g. complaint categories)."
  - "Know the limits of simple text models."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Make sense of customer messages

KFL gets thousands of customer messages — complaints, queries, praise. Turn that **text** into something a model can use and classify messages by type (complaint vs query vs other) so they route automatically. This is NLP's foundation: text to features to prediction.

## Concept

Models need numbers, so text must become **features**:

- **Preprocess**: lowercase, strip punctuation, maybe remove very common stop-words (carefully — sometimes they matter).
- **Bag-of-words / TF-IDF**: represent a message by which words it contains, weighted by how distinctive they are (`TfidfVectorizer`). Simple, fast, surprisingly strong for classification.

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
clf = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000)).fit(train_text, train_labels)
```

- Then any classifier (logistic regression works well on TF-IDF) predicts the category.

**Limits**: bag-of-words ignores word **order** and **meaning** ("not late" vs "late"); it struggles with sarcasm, context and unseen words. Modern NLP uses **embeddings** and **transformer** models that capture meaning and context (the basis of large language models) — far more powerful, more compute, and a later path. Start simple: TF-IDF + logistic regression is a strong, explainable baseline, and often enough for routing.

## Watch it done

Achieng labels a sample of messages, builds a TF-IDF + logistic-regression pipeline, and classifies complaint/query/other with good accuracy. She inspects the most informative words per class ("refund", "late" → complaint). She shows a failure: "parcel was not late, thanks" misclassified, because bag-of-words ignores "not" — motivating embeddings/transformers for harder tasks.

## Lab

1. Take a set of (labelled) customer messages — real or realistic. Preprocess and vectorise with TF-IDF.
2. Train a classifier (logistic regression) to predict the message category; evaluate honestly (precision/recall per class).
3. Inspect the most informative words per class; find and explain one misclassification that shows a limit of bag-of-words.
4. Commit the notebook.

## Your variation

Compare TF-IDF + logistic regression against a tiny embedding-based approach (or describe how an LLM/embedding model would handle the "not late" case) and note the accuracy/compute trade-off.

## Workplace note

Turning text into features and classifying it with a simple, explainable TF-IDF model solves a lot of real routing/triage problems cheaply — and knowing its limits (order, meaning) tells you when to reach for embeddings or an LLM. Starting simple and explainable is as right in NLP as everywhere else.
