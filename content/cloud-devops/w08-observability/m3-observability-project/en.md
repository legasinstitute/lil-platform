---
id: m3-observability-project
lang: en
title: "Project: full observability for the KFL stack"
minutes: 180
outcomes:
  - "Instrument and monitor the whole stack."
  - "Build dashboards and alerts that matter."
  - "Prove you can diagnose a failure."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Make the whole stack operable

Give your whole KFL stack production-grade observability: structured logs, golden-signal metrics, dashboards, SLOs and symptom-based alerts across the services — then prove it works by injecting a failure and diagnosing it from your telemetry alone.

## Concept

This integrates the week into operable monitoring for the full stack: every service emits structured logs and metrics; dashboards show the system's health at a glance; SLOs and alerts cover the user-facing symptoms; and — the real test — when you inject a fault, your telemetry lets you find and explain it *without guessing*. That final proof (fault injected → diagnosed from dashboards/logs/alerts) is what separates real observability from decorative graphs. This monitoring is what keeps your deployed services trustworthy.

## Watch it done

Mohamed instruments the whole stack, builds dashboards and alerts, then injects a fault (a dependency failing). The alert fires, the dashboard shows the symptom, the logs pinpoint the cause — diagnosed in minutes from telemetry alone. 'That,' he says, 'is the whole point: when it breaks, the system tells you what and why.'

## Lab

1. Instrument the whole KFL stack with structured logs and golden-signal metrics.
2. Build dashboards, SLOs and symptom-based alerts across the services.
3. Inject a realistic failure and diagnose it from your telemetry alone (no guessing).
4. Write up the diagnosis as proof; commit everything.

## Your variation

Add a short 'observability gaps' note: what you still couldn't see, and what you'd add next. Knowing your blind spots is part of maturity.

## Workplace note

Full-stack observability that lets you diagnose a failure from telemetry alone is the hallmark of an operable system. It's what turns outages from panic into procedure — and it's exactly what employers mean by production-ready.
