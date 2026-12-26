---
id: m3-eda-report-project
lang: en
title: "Project: an EDA report"
minutes: 180
outcomes:
  - "Turn exploration into a clear findings report."
  - "State what the data supports modelling."
  - "Recommend a modelling approach."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Write up what the data tells us

Before we model, write an **EDA report** for the team: what the shipment data looks like, what drives delay, the data's problems and limits, and what modelling approach the evidence suggests. This decides whether and how we model — and is a core data-science deliverable. Portfolio piece.

## Concept

An EDA report turns exploration into direction:

- **The data**: size, what each row is, key fields, time span, coverage (and gaps).
- **Quality**: missingness, outliers (and what you did), anything that limits trust.
- **Findings**: the drivers of delay the data shows, with the plots/numbers as evidence, and honest caveats (correlation not cause; small samples).
- **Target definition**: define precisely what you will predict — e.g. "late = delivered > X hours after promised" — because a vague target wrecks a model.
- **Recommendation**: regression (predict delay hours) or classification (predict late/not)? Which features look promising? What is the base rate? Any risk (leakage, bias in who is represented)?

Lead with findings a manager can act on; keep the evidence attached; be honest about what the data cannot tell you.

## Watch it done

Achieng writes the report: 18 months of shipments, delay right-skewed, distance and route the main drivers, 7% late (the base rate), a rural-route data gap noted. She defines "late = >3h past promised", recommends starting with classification (late/not) given the business need, flags a leakage risk (a field only known after delivery), and lists candidate features.

## Lab

1. Write `eda-report.md`: the data, its quality and limits, the findings on delay drivers (with evidence and caveats), a precise target definition, and a modelling recommendation (regression vs classification, candidate features, base rate, risks).
2. Keep findings decision-led, evidence attached, honest about limits.
3. Commit the report and the supporting notebook.

## Your variation

List any **data-leakage** risks you can see (features that would not be known at prediction time, like the actual delivery time) and why using them would make a model look great but be useless in production — a trap that fools many beginners.

## Workplace note

An EDA report that defines the target precisely, states the drivers with honest caveats, and recommends an approach is what turns raw data into a modelling plan the team trusts. Catching leakage and bias at this stage saves months — it is senior-level thinking a data scientist can show early.
