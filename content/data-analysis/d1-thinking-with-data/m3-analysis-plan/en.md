---
id: m3-analysis-plan
lang: en
title: "An analysis plan (module proof)"
minutes: 180
outcomes:
  - "Write an analysis plan before touching the data."
  - "Define metrics precisely."
  - "Anticipate risks and limits."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Plan the delivery review

The managers want to know whether delivery service is improving. Write the analysis plan we will follow for the rest of the course. This is your module proof.

## Concept

**Plan sections**
- **Question**: the main question and two or three sub-questions.
- **Stakeholders**: who asks, who decides, who is affected.
- **Data**: sources (deliveries, customers, drivers), period, granularity, known gaps.
- **Metrics**: exact definitions. KFL: **on-time** = delivered and actual_hours <= promised_hours (24 for city, 72 for regional); on-time rate = on-time / delivered; returns rate; average rating (rated deliveries only); revenue = sum of fee_usd.
- **Method**: steps and tools (spreadsheet, SQL, Python), comparisons (by office, month, route, driver).
- **Risks**: data quality, small groups, privacy (customer names), misleading conclusions.

**Interactive:** A plan on one page. Write six short sections before you open the data. They save you from three arguments later.

## Watch it done

Achieng's metric line: "On-time rate = delivered parcels with actual_hours <= promised_hours, divided by all delivered parcels. Returned parcels are excluded and reported separately."

## Lab: module proof

1. Write `DATA/D1/analysis-plan.md` (250+ words) with sections Question, Stakeholders, Data, Metrics, Method, Risks.
2. Run `lil-check da-d1-m3`, then submit for tutor review.

## Your variation

Ask a manager (or friend) to read your metric definitions. Could they calculate them without asking you?

## Check

Answer the questions in this Mission's check.

## Workplace note

Plans like this are how analysts agree with managers before the work starts.
