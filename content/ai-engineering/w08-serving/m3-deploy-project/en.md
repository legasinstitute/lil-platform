---
id: m3-deploy-project
lang: en
title: "Project: deploy and operate the assistant service"
minutes: 180
outcomes:
  - "Deploy the service."
  - "Add observability and alerting."
  - "Operate it against an SLO."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Ship it and keep it healthy

Deploy your assistant service (containerised), add observability — request logs, quality/cost/latency metrics, error tracking — and define a simple SLO and an alert. Operate it as if it were live for KFL support.

## Concept

Deployment is not the finish line; operation is. **Containerise** (Docker, pinned versions) so it runs anywhere; deploy it; then add **observability**: structured logs (no secrets/PII), metrics (requests, p95 latency, cost, cache-hit, error rate, and a running quality signal), and error tracking. Define an **SLO** (e.g. 99% of requests under 3s, error rate under 1%) and an **alert** when it's breached. This is MLOps/LLMOps: the discipline that keeps an AI feature trustworthy in production, not just impressive in a demo.

## Watch it done

Fatima containerises the service, deploys it, and wires metrics to a dashboard with an alert on p95 latency and error rate. She sets an SLO and runs a load test — one alert fires, she tunes the rate limit. 'A deployed system you can see and get paged on is a real system,' she says. 'Now the capstone is the whole thing, done to this standard.'

## Lab

1. Containerise the service with pinned versions and deploy it.
2. Add structured logging (no secrets/PII), metrics (latency, cost, errors, quality signal) and error tracking.
3. Define an SLO and an alert on breach; run a small load test.
4. Write a one-page runbook (how to deploy, what the alerts mean, what to do); commit everything.

## Your variation

Add a cost alert too, so a sudden spend spike pages someone before the bill does.

## Workplace note

A deployed, observable, alerting service with a runbook is production-grade AI engineering. This operational discipline is what separates a feature that survives contact with real users from one that quietly breaks.
