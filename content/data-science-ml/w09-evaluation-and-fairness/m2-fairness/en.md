---
id: m2-fairness
lang: en
title: "Fairness and bias"
minutes: 180
outcomes:
  - "Measure whether a model treats groups differently."
  - "Understand where bias comes from."
  - "Decide and act when a model is unfair."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Is the model fair?

A model that predicts well on average can still treat some groups unfairly — and if ours deprioritises shipments to certain regions or customers, that is a real harm and a real risk. Measure the delay model's fairness across groups, understand where bias comes from, and decide what to do about it.

## Concept

**Bias** enters ML from biased data (past unfairness, under-represented groups), biased labels, and features that act as **proxies** (region standing in for ethnicity or income). A model trained on it can **repeat or amplify** the unfairness.

**Measure** fairness by comparing model behaviour across groups (region, customer type):

- **Performance parity**: is accuracy/recall similar across groups, or much worse for one?
- **Error parity**: are false-negative rates (missed lates) or false-positive rates similar? A model that misses lates far more for rural customers under-serves them.
- **Selection rates** and the **four-fifths rule of thumb** (a group's positive rate < 80% of the top group's is a warning sign) — as used in hiring law.

No single definition fits all; some fairness criteria are mathematically incompatible, so you choose which matters here with stakeholders. **Act**: if unfair, options include better/more representative data, removing proxy features, reweighting, adjusting thresholds per group (with care and transparency), or not shipping. Document what you measured and decided.

## Watch it done

Achieng measures recall by region: 0.75 urban, 0.38 rural — the warning system misses rural lates far more, a clear harm. She traces it to under-represented rural data and a proxy feature. She reports it to stakeholders, recommends collecting more rural data and a per-region threshold as a stopgap, and documents the decision — rather than quietly shipping an unfair model.

## Lab

1. Choose a sensitive grouping present (or constructible) in the data (region, customer type). Measure performance and error-rate parity across groups; apply the four-fifths rule of thumb to selection rates.
2. Interpret: is the model unfair to a group? Investigate a likely source (under-representation, a proxy feature).
3. Decide and document an action (more data, remove proxy, per-group threshold, or do-not-ship) with its trade-offs.
4. Commit a `FAIRNESS.md` and the notebook.

## Your variation

Show how an aggregate metric (overall recall looks fine) can hide a serious per-group disparity — and argue why fairness must be checked per group, not just overall.

## Workplace note

Measuring fairness across groups, understanding bias sources, and acting (or refusing to ship) when a model is unfair is now an ethical and legal expectation of ML work. A data scientist who checks per-group — not just the flattering aggregate — and documents the decision protects real people and the organisation alike.
