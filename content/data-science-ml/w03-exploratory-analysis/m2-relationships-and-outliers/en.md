---
id: m2-relationships-and-outliers
lang: en
title: "Relationships, groups and outliers"
minutes: 150
outcomes:
  - "Quantify relationships between variables."
  - "Investigate outliers rather than just deleting them."
  - "Segment data to find patterns."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Dig into what drives delay

Go deeper than single plots: quantify which features relate to delay, segment by group to find where delay concentrates, and investigate the outliers — the 24-hour delays might be the most important cases, not noise to delete. This sharpens what the model should learn.

## Concept

- **Correlation matrix / heatmap**: see at a glance which numeric features relate to delay and to each other (`df.corr()`); strongly correlated features (distance and travel time) carry overlapping information — relevant later for feature choice.
- **Grouped summaries**: `groupby` delay by route, by urgent/not, by month — find where delay concentrates (defects cluster, as in testing).
- **Outliers**: do not reflexively delete them. Investigate: are the 24h delays data errors, or real events (a road closed, a breakdown)? Real extreme cases may be exactly what matters to predict. Decide and document, as in cleaning.
- **Segmentation**: patterns often appear only within a group ("distance drives delay on rural routes but not urban") — look within segments, not just overall (beware Simpson's paradox, where an overall trend reverses within groups).

## Watch it done

Achieng builds a correlation heatmap (distance and weight relate to delay; two features are near-duplicates), groups delay by route x urgent (urgent helps a lot on long routes only), and investigates the 24h+ outliers — most are real weather/road events, which she keeps and flags, not deletes. She checks one overall trend holds within segments.

## Lab

1. Build a correlation matrix/heatmap of numeric features and delay; note the strongest relationships and any near-duplicate features.
2. Produce grouped summaries that locate where delay concentrates (by route, urgent, month).
3. Investigate the top outliers: decide (with reasons) whether each is an error or a real case to keep; document it.
4. Commit the notebook with findings.

## Your variation

Find a case where an overall trend differs within a segment (or construct a plausible one) and explain how modelling the whole dataset blindly could mislead — the value of segmentation.

## Workplace note

Quantifying relationships, segmenting to find where effects live, and investigating outliers instead of deleting them is how data scientists find the real drivers and avoid being fooled by aggregates. It is also where domain knowledge (how deliveries actually work) pays off most.
