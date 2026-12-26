---
id: m1-build-and-ship
lang: en
title: "Capstone part 1: build, evaluate, deploy, monitor"
minutes: 480
outcomes:
  - "Integrate the whole course into one ML service."
  - "Meet an honest, responsible definition of done."
  - "Deploy a monitored prediction service."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Ship the shipment-delay predictor — end to end

This is it. Take everything and ship the **shipment-delay prediction service**: from clean data to a model, honestly evaluated and checked for fairness, deployed as a monitored, containerised API the portal can call, with the responsibility and communication done. This is the centre of your data-science portfolio.

## Concept

Judge the capstone against a **definition of done for ML**, not a metric:

- **Data**: clean, documented, leakage-checked (weeks 1-3).
- **Model**: regression or classification (your choice from the business need), compared fairly to baselines, built in a leakage-safe pipeline (weeks 4-8).
- **Honest evaluation**: proper split/CV, truthful metrics at a justified operating point, error analysis, with uncertainty (week 9).
- **Fairness**: per-group check, any disparity surfaced and addressed or documented (week 9).
- **Deployed**: the exact pipeline served as a validated, containerised API (`/predict`, `/health`), with the operating threshold (week 12).
- **Monitored**: prediction logging, drift/performance monitoring, a retrain + safe-redeploy plan (week 12).
- **Responsible & communicated**: a model card, a responsible-ML review, and a plain-language explanation for users (weeks 9, 13).

Plan first; cut scope to what you can do *well* and *honestly* in the week. Reuse everything from the weekly projects — this is the integration and completion of it into one shipped, trustworthy service.

## Watch it done

You build this one. Everything is already in your weekly projects; the capstone assembles it into one honest, deployed, monitored, documented service and makes the deploy decision responsibly.

## Lab

1. Plan: the problem, the target definition, your definition of done.
2. Build end to end: clean data → leakage-safe model → honest evaluation + fairness → containerised prediction API → monitoring.
3. Make the deploy decision from your evaluation/fairness report; deploy (locally/containerised) with monitoring; document a model card, responsible-ML review and a plain-language explainer.
4. Commit everything with a README tying it together and the definition-of-done status.

## Your variation

Add one extension of your own — a second useful prediction (expected delay hours alongside late/not), a small dashboard of live metrics, or a what-if endpoint — something that makes the service distinctly yours.

## Workplace note

An end-to-end ML service — honestly evaluated, fair, deployed, monitored, documented and responsibly decided — that you built and can defend is the strongest proof a junior data scientist can show. This is not an exercise; it is a trustworthy product, and evidence you can do the job the right way.
