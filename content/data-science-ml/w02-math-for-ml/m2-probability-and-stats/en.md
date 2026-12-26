---
id: m2-probability-and-stats
lang: en
title: "Probability and statistics for ML"
minutes: 180
outcomes:
  - "Use distributions, mean/variance and correlation."
  - "Reason about uncertainty and sampling."
  - "Avoid common statistical traps."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Think in probabilities, not certainties

Models output probabilities and estimates, not facts, and data is a sample, not the whole truth. Build the statistical intuition to reason about that: distributions, variability, correlation (and its trap), and why a result from a sample might not hold. This keeps you from fooling yourself — the biggest risk in ML.

## Concept

- **Distributions**: data has a shape (delays might be right-skewed — many small, a few huge). Summaries (mean, median, standard deviation) describe it, but always look at the shape; the mean of a skewed distribution misleads.
- **Variability & sampling**: your data is a **sample**; another week's data would differ. An estimate from a sample has **uncertainty** — a difference between two routes might be noise, not real. Bigger samples, less noise.
- **Correlation**: how two things move together (`-1..1`). Useful for spotting relationships — but **correlation is not causation** (ice-cream sales and delays both rise in summer; ice cream does not cause delay). And a correlation in a sample can be a fluke.
- **Base rates**: if only 5% of shipments are late, a model that always says "on time" is 95% "accurate" and useless — why accuracy alone lies (you will meet this again in evaluation).

The through-line: treat every number as an estimate with uncertainty, and never read causation into correlation.

## Watch it done

Achieng plots the delay distribution (right-skewed; she reports median not mean), computes correlations between features and delay (distance correlates; urgent less so), and warns the team: the Bo-route "looks worse" but the sample is tiny — the difference may be noise. She shows the 95%-accurate-but-useless base-rate trap with the late/on-time split.

## Lab

1. Plot the distribution of delays; describe its shape; choose and justify the right summary (mean vs median).
2. Compute correlations between features and delay; pick one strong correlation and argue whether it could be causal or not, and why.
3. Show the base-rate issue: the share of late shipments, and why a "always on time" predictor's accuracy is misleading.
4. Commit the notebook with your reasoning.

## Your variation

Take two routes with different mean delays and argue, from the sample sizes and spread, whether the difference is likely real or could be noise — the start of thinking about statistical significance.

## Workplace note

The statistical humility to say "this is an estimate, it has uncertainty, and correlation is not cause" is what separates a trustworthy data scientist from one who ships confident nonsense. Every later week's evaluation rests on this mindset.
