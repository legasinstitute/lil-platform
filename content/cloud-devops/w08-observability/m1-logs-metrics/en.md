---
id: m1-logs-metrics
lang: en
title: "Logs, metrics and the three pillars"
minutes: 120
outcomes:
  - "Produce useful structured logs."
  - "Expose and collect metrics."
  - "Know what to measure."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Make the system observable

You can't operate what you can't see. Make a KFL service observable: emit structured logs, expose metrics, and decide what actually matters to measure — so that when something breaks, you can tell what and why.

## Concept

**Observability** is being able to understand a system's state from its outputs. The pillars: **logs** (timestamped events — make them *structured* (JSON) so they're searchable, and never log secrets/PII), **metrics** (numeric time-series — request rate, error rate, latency, resource use) exposed for collection, and **traces** (a request's path across services). The skill is measuring what matters: Google's 'four golden signals' — latency, traffic, errors, saturation — tell you most of what you need about a service's health. You instrument the service to emit these, then collect them.

## Watch it done

Mohamed adds structured JSON logging (no secrets) and exposes a metrics endpoint with request count, error count and latency. He explains the four golden signals and maps each to a metric. 'When this breaks at 2am,' he says, 'these are what tell me what's wrong — if I logged and measured the right things.'

## Lab

1. Add structured (JSON) logging to a KFL service; ensure no secrets/PII are logged.
2. Expose metrics (at least the four golden signals: latency, traffic, errors, saturation).
3. Write a short note on what you chose to measure and why.
4. Commit the instrumented service.

## Your variation

Add a correlation/request ID to logs so you can follow a single request's journey — the beginning of tracing.

## Workplace note

A service instrumented with useful structured logs and the right metrics is one you can actually operate. Good observability turns a 2am mystery outage into a quick diagnosis.
