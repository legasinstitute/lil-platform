---
id: m3-deployment-project
lang: en
title: "Project: a monitored prediction service"
minutes: 180
outcomes:
  - "Deploy a model service with monitoring."
  - "Containerise and document operations."
  - "Hand over a production-ready ML service."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Hand me a production-ready service

Bring it together: the late-shipment model as a **containerised, documented, monitored** prediction service the portal can call, with logging, health, drift/performance monitoring and a retrain plan. This is the deployable artifact at the heart of the capstone. Portfolio piece.

## Concept

A production-ready ML service is more than `/predict`:

- **The service**: FastAPI serving the exact pipeline, validated input, `/predict` (probability + decision at the operating threshold), `/health`, model-version in responses.
- **Containerised**: a Dockerfile so it runs the same anywhere (as in the Web Dev course); secrets via environment, nothing baked in.
- **Observable**: structured logging of requests/predictions (no personal data), and the monitoring from the last module (drift + performance + alert).
- **Operable**: a README/runbook — how to run it, the endpoints, the model version and metrics, the retrain trigger and safe-redeploy steps, and the known limits (from the model card and evaluation report).
- **Safe**: human-in-the-loop intended use; never auto-acts on a prediction.

The deliverable is a service someone else could run, call, monitor and maintain — the real finish line of applied ML.

## Watch it done

Achieng containerises the FastAPI service, wires structured logging and the drift/performance monitor, and writes the runbook: endpoints, how to run with Docker, model version and live metrics, the retrain trigger and redeploy checklist (re-evaluate + fairness), and the limits. A colleague runs `docker compose up`, calls `/predict`, and sees predictions logged and the monitor updating.

## Lab

1. Containerise your FastAPI prediction service (Dockerfile; secrets via env; nothing baked in). Include `/predict`, `/health`, and model-version in responses.
2. Wire structured prediction logging (no personal data) and the drift/performance monitoring.
3. Write a `RUNBOOK.md`: how to run, endpoints, model version/metrics, retrain trigger + safe-redeploy steps, known limits.
4. Commit everything; confirm a colleague (or you, fresh) could run and call it from the runbook alone.

## Your variation

Add a `/model-info` endpoint returning the model version, training date and headline metrics — so anyone calling the service can see what they are relying on.

## Workplace note

A containerised, observable, documented prediction service with a retrain plan and a runbook is what "deploying a model" actually means on a professional team — the bridge from a notebook to real use. Being able to hand that over, safe and operable, is the capstone skill of applied machine learning.
