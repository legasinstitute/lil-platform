---
id: m2-dimensionality-reduction
lang: en
title: "Dimensionality reduction and visualisation"
minutes: 150
outcomes:
  - "Reduce many features to a few with PCA."
  - "Visualise high-dimensional data in 2D."
  - "Know what is lost in reduction."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** See the shape of the data

When shipments have many features, you cannot plot them. **Dimensionality reduction** (PCA) compresses many features into a few you can visualise, revealing structure — and it speeds up and de-noises models. Use it to see the shipment data in 2D and to understand what it is doing.

## Concept

**Principal Component Analysis (PCA)** finds new axes (components) that capture the most variance, letting you keep a few and drop the rest:

```python
from sklearn.decomposition import PCA
Xs = StandardScaler().fit_transform(X)       # scale first, again
pca = PCA(n_components=2).fit(Xs)
coords = pca.transform(Xs)                    # each row in 2D
pca.explained_variance_ratio_                 # how much variance each component keeps
```

Plot the first two components coloured by cluster or by late/not — you *see* whether groups separate. PCA also **de-noises** and **speeds up** models by cutting redundant/correlated features (recall near-duplicate features from EDA). **What is lost**: components are combinations of original features, so they are harder to interpret, and low-variance information is discarded — check `explained_variance_ratio_` to know how much you kept. For purely *visualising* clusters, **t-SNE/UMAP** give nicer 2D pictures but distort distances — use them to look, not to measure.

## Watch it done

Achieng scales, runs PCA to 2D (first two components keep 80% of variance), and plots points coloured by cluster — the segments separate cleanly, confirming the clustering. She notes component 1 is mostly distance+time (correlated), and that she would keep 5 components (95% variance) if feeding a model, not 2.

## Lab

1. Scale features; run PCA. Report `explained_variance_ratio_`; decide how many components keep "enough" variance.
2. Reduce to 2D and plot, coloured by cluster (week 6) or by late/not; describe what the picture shows.
3. State what is lost (interpretability, low-variance info) and when you would use more components.
4. Commit the notebook with the plot and explanation.

## Your variation

Train your week-5 classifier on the PCA-reduced features and compare its score and speed to the full-feature version — showing the trade-off reduction makes.

## Workplace note

Dimensionality reduction lets you see high-dimensional data, speed up models and cut redundancy — while knowing what you discard. Using PCA to visualise structure and de-noise, and t-SNE/UMAP only to look (never to measure distances), is a mark of a data scientist who understands their tools' limits.
