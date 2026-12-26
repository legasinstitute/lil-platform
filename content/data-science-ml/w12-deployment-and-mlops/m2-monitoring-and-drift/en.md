---
id: m2-monitoring-and-drift
lang: en
title: "Monitoring and drift"
minutes: 180
outcomes:
  - "Monitor a model in production."
  - "Detect data and concept drift."
  - "Decide when to retrain."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Models rot — watch ours

A deployed model does not stay good. The world changes — new routes, a fuel crisis, a rainy season — and the model's accuracy quietly decays. Set up **monitoring** so we notice *before* customers do, and know when to **retrain**. A model you ship and forget is a liability.

## Concept

Models degrade through **drift**:

- **Data drift**: the inputs change (new routes, different weight mix) — the model sees data unlike its training.
- **Concept drift**: the relationship changes (a new depot makes a once-slow route fast) — the old patterns no longer hold.

**Monitor** in production:

- **Operational**: latency, error rate, request volume (like any service, week-12 web).
- **Input monitoring**: track feature distributions; alert when they drift from training (e.g. a population-stability metric or simple distribution comparison).
- **Performance monitoring**: once true outcomes arrive (did the shipment end up late?), compare predictions to reality over time — the real signal that the model is decaying. Watch precision/recall, not just accuracy.
- **Feedback loop**: log predictions and later the actual outcome, so you can measure live performance and build the next training set.

**Retrain** when performance drops below a threshold or drift is significant — on a schedule and/or triggered by monitoring. Automate carefully (and re-evaluate + re-check fairness before redeploying — never auto-ship a worse or unfair model).

## Watch it done

Achieng logs every prediction and later joins the real outcome. A dashboard tracks weekly recall and feature distributions. Two months in, recall drifts down and the distance distribution has shifted (new rural routes) — data drift. The alert fires; she retrains on fresh data, re-evaluates and re-checks fairness, and redeploys only because the new model is genuinely better.

## Lab

1. Add prediction logging to your service (inputs, prediction, timestamp, model version) — no personal data/secrets.
2. Simulate production over time: feed data whose distribution shifts; compute and plot a drift signal (feature distribution change) and, where outcomes are available, live performance (recall) over time.
3. Define a retrain trigger (performance threshold or drift level) and the safe redeploy rule (re-evaluate + re-check fairness first).
4. Write `MONITORING.md`; commit.

## Your variation

Inject a concept drift (flip the late-rate on one route partway through) and show your performance monitor catching the decay that an input-only monitor would miss — why you need outcome monitoring, not just input monitoring.

## Workplace note

Monitoring for drift, measuring live performance against real outcomes, and retraining safely is what keeps a deployed model trustworthy over time — the core of MLOps. A data scientist who builds the feedback loop and never auto-ships an unchecked retrain is the one a business can rely on in production.
