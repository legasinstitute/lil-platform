---
id: m2-governance
lang: en
title: "Governance: model cards, audit logs and policy"
minutes: 120
outcomes:
  - "Write a model card."
  - "Design audit logging."
  - "Know the regulatory context (EU AI Act, data protection)."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Document and govern the system

Governance is what lets an organisation deploy AI accountably. Produce the governance artefacts for your assistant: a model/system card, an audit-logging design, and a short note on the regulatory context that applies.

## Concept

**Model/system cards** document what the system is, its intended use, its data, its known limits and risks, and how it was evaluated — so anyone adopting or auditing it understands it. **Audit logging** records inputs, outputs, tool calls and decisions (safely, respecting privacy) so the system's behaviour can be reviewed after the fact — essential for incidents and accountability. **Regulatory context**: data-protection law (GDPR and local equivalents) governs the personal data flowing through, and risk-based AI regulation like the **EU AI Act** imposes obligations on higher-risk systems. You don't need to be a lawyer, but you must know enough to flag what applies and build the records that compliance needs.

## Watch it done

Fatima writes a system card (purpose: KFL support; data: help-centre docs + tickets; limits: no live legal/medical advice; evaluation: golden set + judge; risks: injection residual, hallucination residual). She designs audit logs that capture each interaction without storing raw PII in the clear, and notes the data-protection and EU AI Act considerations for a customer-facing support AI. 'This is what makes deployment accountable,' she says.

## Lab

1. Write a model/system card for your assistant (purpose, data, limits, risks, evaluation).
2. Design audit logging that records interactions and decisions while respecting privacy.
3. Write a short note on the regulatory context (data protection, EU AI Act risk tiers) relevant to a support AI.
4. Commit all three.

## Your variation

Add a data-retention line: how long logs are kept and why — over-retention of customer data is itself a risk.

## Workplace note

Governance artefacts — a system card, audit logs, a grasp of the rules — are what let a serious organisation adopt your AI. Without them, legal and compliance will (rightly) block the launch.
