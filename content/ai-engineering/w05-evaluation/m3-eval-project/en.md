---
id: m3-eval-project
lang: en
title: "Project: an evaluation report that drives a decision"
minutes: 150
outcomes:
  - "Run a full evaluation across options."
  - "Make an evidence-based recommendation."
  - "Communicate results to non-engineers."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Let the evidence choose

Use your evaluation harness to make a real decision: compare two models (a small local one vs a larger one) and two prompt/retrieval variants on your golden set, then recommend what KFL should ship — with the numbers to back it.

## Concept

Evaluation exists to drive decisions. Run the matrix — models × variants — over your golden set and judge, collecting quality, cost and latency for each. Then write a recommendation a manager can act on: not 'model B feels better' but 'model B scores 8% higher on faithfulness for 3× the cost and 2× the latency; for our FAQ traffic the small model passes our bar, so ship the small model and revisit if the hard-question rate rises.' Evidence, trade-offs, a clear call. This is what senior AI engineers are paid for.

## Watch it done

Fatima runs four configurations through the harness, tabulates quality/cost/latency, and writes a one-page recommendation: ship the small local model with the improved retrieval, because it passes the quality bar at a fraction of the cost, and set an alert on the hard-question rate. The decision is defensible because it's measured.

## Lab

1. Define the options to compare (≥2 models, ≥2 prompt/retrieval variants).
2. Run them all through your evaluation harness; collect quality, cost and latency.
3. Write a one-page recommendation with a table and a clear, justified call.
4. Commit the results, the report and the raw eval outputs.

## Your variation

Include a 'what would change our mind' line — the condition under which you'd revisit the decision. Good engineering states its own expiry.

## Workplace note

An evaluation that ends in a clear, evidence-backed recommendation is how AI engineering earns trust with the business. Numbers without a decision are noise; a decision without numbers is a guess.
