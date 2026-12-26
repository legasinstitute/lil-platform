---
id: m1-slo-reliability
lang: en
title: "Reliability engineering: SLOs, error budgets, toil"
minutes: 120
outcomes:
  - "Define SLIs, SLOs and error budgets."
  - "Balance reliability against change velocity."
  - "Identify and reduce toil."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Engineer for reliability, measurably

Reliability is engineered, not hoped for. Define it measurably for a KFL service: SLIs (what you measure), SLOs (the target), and an error budget (how much unreliability is acceptable) — and use the budget to balance shipping features against staying stable.

## Concept

Site Reliability Engineering makes reliability a measurable, managed quantity. An **SLI** is an indicator you measure (e.g. request success rate); an **SLO** is the target for it (e.g. 99.9%); the **error budget** is the allowed shortfall (0.1% of requests may fail). The budget is the key insight: 100% reliability is the wrong target (impossibly costly and it halts change), so you spend the budget deliberately — ship fast while it's healthy, slow down and stabilise when it's spent. And you reduce **toil** (repetitive manual ops work) through automation so engineers do engineering, not drudgery.

## Watch it done

Mohamed sets an SLI (success rate), an SLO (99.9%), and the resulting error budget. He shows the rule: budget healthy → ship features; budget exhausted → freeze features and fix reliability. He points at a manual weekly chore and automates it. 'Reliability is a number you manage,' he says, 'and toil is the enemy of doing real work.'

## Lab

1. Define SLIs, an SLO and the error budget for a KFL service.
2. Explain how the error budget governs the trade-off between new features and stability.
3. Identify a piece of toil and propose (or build) an automation to remove it.
4. Commit the reliability definitions and the toil analysis.

## Your variation

Add how you'd measure the SLO from your W8 metrics — tying reliability targets to real telemetry, not aspiration.

## Workplace note

Defining reliability with SLOs and error budgets turns 'is it reliable enough?' from an argument into a decision backed by data. It's the core discipline of SRE and increasingly expected of DevOps engineers.
