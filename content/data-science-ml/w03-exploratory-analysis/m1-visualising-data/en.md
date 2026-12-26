---
id: m1-visualising-data
lang: en
title: "Visualising data"
minutes: 180
outcomes:
  - "Plot distributions and relationships."
  - "Choose the right chart for the question."
  - "Read a plot critically."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Look at the data before you model it

Never model data you have not looked at. Plot the shipment data to understand it: the shape of delays, how delay relates to distance and route, where the outliers are. Good EDA finds the story — and the traps — before any model.

## Concept

**Exploratory data analysis (EDA)** uses plots and summaries to understand data. Match chart to question:

- **Histogram**: the distribution of one number (delay) — shape, skew, outliers.
- **Box plot**: compare a number across groups (delay by route).
- **Scatter plot**: relationship between two numbers (distance vs delay) — look for trend, spread, outliers.
- **Bar chart**: a count or value per category.

With matplotlib/pandas:

```python
df["delay_hours"].hist(bins=30)
df.plot.scatter(x="distance_km", y="delay_hours", alpha=0.3)
df.boxplot(column="delay_hours", by="route")
```

**Read critically**: a trend can be driven by a few outliers; a group difference can be tiny samples; always check axes and units. EDA is where you form hypotheses ("delay rises with distance, except urgent ones") that modelling will test — and where you catch data problems a summary hides.

## Watch it done

Achieng plots the delay histogram (right-skewed, a few 24h+ outliers), a distance-vs-delay scatter (clear upward trend with heavy spread), and delay-by-route box plots (one rural route much worse). She spots a cluster of exactly-zero delays that turn out to be un-recorded, not on-time — a data problem a mean would have hidden.

## Lab

1. Plot the distribution of delay (histogram), delay vs distance (scatter), and delay by route (box plot), with titled, labelled axes.
2. Write what each plot tells you, including outliers and any data problems you spot.
3. Form two hypotheses about what drives delay that modelling could test.
4. Commit the notebook with plots and notes.

## Your variation

Make one deliberately misleading version of a plot (truncated axis or cherry-picked range) and the honest version beside it, and explain how the misleading one would fool a manager — ties to honest reporting.

## Workplace note

Skilled EDA is where data scientists find both the real signal and the hidden problems — before wasting weeks modelling bad data or chasing an outlier-driven mirage. "Look at the data first, critically" is a habit that pays off in every project.
