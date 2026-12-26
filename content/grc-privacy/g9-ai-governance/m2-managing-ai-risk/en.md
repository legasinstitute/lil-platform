---
id: m2-managing-ai-risk
lang: en
title: "Managing AI risk"
minutes: 150
outcomes:
  - "Describe the NIST AI Risk Management Framework."
  - "Map AI governance activities to its functions."
  - "Plan human oversight."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** How do we manage AI risks?

We need a practical way to manage AI risks. Map the activities in `rmf-activities.csv` to the NIST AI RMF functions.

## Concept

The **NIST AI Risk Management Framework (AI RMF 1.0)** is free and voluntary. Four functions:
- **Govern**: culture, policies, roles, accountability, inventory of AI systems.
- **Map**: understand the context, intended use, users, affected people and possible harms.
- **Measure**: test and track accuracy, bias, robustness, security, privacy.
- **Manage**: prioritise and act on risks, monitor after deployment, respond to incidents, retire systems.

Trustworthy AI characteristics include validity and reliability, safety, security and resilience, accountability and transparency, explainability, privacy, and fairness with harmful bias managed. **ISO/IEC 42001** (2023) specifies an AI management system, similar in style to ISO 27001.

**Human oversight**: decide who reviews AI outputs before they affect people (loan decisions, hiring), and how people can challenge decisions.

**Interactive:** Govern, map, measure, manage. KFL buys a tool that ranks applicants. Take it through the four functions before it judges anyone.

## Watch it done

Ngozi maps M3, testing accuracy and bias on local data: Measure. M8, withdrawing a harmful model and recording why: Manage.

## Lab

1. Read `GRC/G9/rmf-activities.csv`.
2. Write `GRC/G9/rmf.csv` (`id,function`) with `govern`, `map`, `measure`, `manage`.
3. Run `lil-check grc-g9-m2`.

## Your variation

For the CV-screening tool, write who reviews its outputs and how applicants can challenge a decision.

## Check

Answer the questions in this Mission's check.

## Workplace note

Frameworks like the AI RMF give organisations a shared plan for AI risk; GRC teams lead it.
