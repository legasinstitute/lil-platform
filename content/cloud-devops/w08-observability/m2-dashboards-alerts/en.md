---
id: m2-dashboards-alerts
lang: en
title: "Dashboards, alerts and SLOs"
minutes: 150
outcomes:
  - "Collect metrics with Prometheus."
  - "Visualise with Grafana."
  - "Alert on symptoms, not noise."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** See it and get paged when it matters

Metrics are useless unseen. Stand up Prometheus and Grafana (via Compose), build a dashboard for your KFL service's golden signals, define an SLO, and set an alert that fires on real user-facing problems — not on noise.

## Concept

**Prometheus** scrapes and stores metrics; **Grafana** visualises them in dashboards. But the point isn't pretty graphs — it's **actionable alerting**. You define an **SLO** (e.g. 99% of requests under 300ms, error rate under 1%) and alert when it's at risk. Good alerts fire on **symptoms users feel** (high error rate, high latency) not on causes or noise (a single CPU spike) — because an alert that pages you for nothing trains you to ignore alerts, which is how real outages get missed. You build the dashboard, the SLO, and one good alert.

## Watch it done

Mohamed runs Prometheus + Grafana in Compose, scrapes his service, and builds a dashboard of the golden signals. He sets an SLO and an alert that fires when the error rate crosses the threshold — a symptom users feel — not on every CPU blip. He breaks the service and watches the alert fire. 'Alert on what users feel,' he says. 'Noise is how you miss the real thing.'

## Lab

1. Run Prometheus and Grafana (via Compose) and scrape your service's metrics.
2. Build a Grafana dashboard of the golden signals.
3. Define an SLO and set one alert that fires on a real user-facing symptom.
4. Trigger it by breaking the service; commit the configs and dashboard.

## Your variation

Write one line for the alert's 'what to do when this fires' — an alert without a response is only half an alert.

## Workplace note

A dashboard plus symptom-based alerting tied to an SLO is what lets a team run a service reliably and sleep at night. Alert noise, by contrast, guarantees that a real outage will one day be ignored.
