---
id: m1-kmeans-clustering
lang: en
title: "Clustering with k-means"
minutes: 180
outcomes:
  - "Group data without labels using k-means."
  - "Choose and interpret the number of clusters."
  - "Scale features before clustering."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** What kinds of shipments do we have?

Not everything is prediction. Sometimes you want to **find structure** — what natural groups of shipments exist (by distance, weight, delay)? That is **clustering**, unsupervised learning with no labels. Segment KFL's shipments into meaningful groups the operations team can act on.

## Concept

**Unsupervised learning** finds patterns in unlabelled data. **k-means** groups rows into `k` clusters by similarity:

```python
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
Xs = StandardScaler().fit_transform(X)          # scaling is essential
km = KMeans(n_clusters=4, n_init=10, random_state=0).fit(Xs)
labels = km.labels_                              # each row's cluster
```

**Scaling first is essential**: k-means uses distance, so a feature in km (0-500) would dwarf one in 0/1 — standardise so features count equally. **Choosing k**: no labels to tell you; use the **elbow method** (plot within-cluster error vs k, look for the bend) and the **silhouette score**, then — crucially — check the clusters **make sense** to a domain expert. **Interpret**: describe each cluster by its feature averages ("cluster 2 = long rural urgent shipments, often late"). Clustering is exploratory — the value is interpretable groups, not a number.

## Watch it done

Achieng scales the features, uses the elbow and silhouette to pick k=4, and profiles the clusters: short-urban (rarely late), long-rural (often late), heavy-bulk, and urgent-express. Operations immediately recognise them and can treat each differently. She notes a cluster is tiny and fragile, and that k-means assumes round, similar-size clusters.

## Lab

1. Select features; **scale** them. Run k-means for a range of k; use the elbow and silhouette to choose k.
2. Fit the chosen k-means; profile each cluster by its feature averages and give it a plain-language name.
3. Sanity-check: do the clusters make operational sense? Note any that are fragile or where k-means' assumptions may not hold.
4. Commit the notebook with the cluster profiles.

## Your variation

Run k-means **without** scaling and show how the clusters are dominated by the largest-range feature — proving why scaling matters for distance-based methods.

## Workplace note

Clustering to find and name natural segments is how data science turns a mass of records into groups a business can act on differently. Scaling first, choosing k with method *and* domain sense, and interpreting clusters in plain language is what makes the result useful rather than arbitrary.
