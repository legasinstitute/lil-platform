---
id: m3-kfl-dashboard
lang: en
title: "A KFL dashboard (module proof)"
minutes: 270
outcomes:
  - "Design a dashboard for a specific audience."
  - "Choose KPIs and charts."
  - "Document data source and refresh."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** A one-page dashboard

Build a one-page dashboard for KFL's operations managers and write its specification. This is your module proof.

## Concept

**Dashboard rules**: one audience, a few questions, KPIs at the top (deliveries, revenue, on-time rate, average rating, returns) with targets or previous period, 3 to 5 charts below, filters only if needed, consistent colours, date range shown, source and refresh noted.

Build it as one PNG (matplotlib subplots), an HTML page (pandas plus matplotlib images, or a library such as Plotly if you install it), a Calc sheet exported as PDF/PNG, or Metabase (optional).

**Specification** sections: Audience, Questions, KPIs (with definitions and current values), Charts, Data source, Refresh (how and how often).

**Interactive:** A one-page dashboard. Draw boxes before you build charts. What does Mariama look at every Monday at 08:00?

## Watch it done

Achieng's KPI row: 3,000 deliveries; on-time rate with target 80%; average rating; returns. Below: on-time by office, monthly trend, delivery-time distribution, worst routes.

## Lab: module proof

1. Save `DATA/D8/dashboard/dashboard.png` or `dashboard.html`.
2. Write `DATA/D8/dashboard/dashboard-spec.md` (200+ words) with sections Audience, Questions, KPIs, Charts, Data source, Refresh, stating total deliveries and the on-time rate (1 decimal).
3. Run `lil-check da-d8-m3`, then submit for tutor review.

## Your variation

Show your dashboard to someone for ten seconds, then hide it. What do they remember?

## Check

Answer the questions in this Mission's check.

## Workplace note

Dashboards are a core analyst deliverable and a great portfolio piece.
