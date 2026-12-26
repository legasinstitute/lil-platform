---
id: m3-data-project
lang: en
title: "Project: protect sensitive data across an app"
minutes: 150
outcomes:
  - "Protect data end to end."
  - "Apply crypto and secrets correctly."
  - "Document the data-protection posture."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Protect the data that matters

Protect sensitive data across a practice app end to end: TLS everywhere, sensitive data encrypted at rest with proper key handling, secrets managed safely, and minimal data exposure — documented as a data-protection posture. Because data is what breaches are ultimately about.

## Concept

This integrates the week into end-to-end data protection. You ensure **TLS everywhere** (nothing sensitive over plain HTTP), **sensitive data encrypted at rest** with vetted crypto and proper **key management** (keys not stored with the data, not hardcoded), **secrets managed** safely (W6.2), and **data minimisation** (don't collect, log or expose more sensitive data than needed — the data you don't hold can't leak). You document the **data-protection posture**: what sensitive data exists, how it's protected in transit and at rest, how keys and secrets are handled, and the residual risk. Breaches are ultimately about data, so protecting it end to end is the point of much of this course.

## Watch it done

Hawa maps the app's sensitive data, ensures TLS everywhere, encrypts the sensitive-at-rest data with keys managed separately, secures the secrets, and strips sensitive data from logs (minimisation). She documents the posture. 'Breaches are about data,' she says. 'Protect it in transit and at rest, manage the keys properly, and don't hold what you don't need. Then even a breach exposes far less.'

## Lab

1. Map the sensitive data in a practice app; ensure TLS everywhere.
2. Encrypt sensitive data at rest with vetted crypto and proper key management (keys separate from data).
3. Manage secrets safely and minimise sensitive data in logs/exposure.
4. Document the data-protection posture (what's protected, how, residual risk); commit it.

## Your variation

Add a data-minimisation note: what sensitive data you stopped collecting/logging and why that reduces breach impact.

## Workplace note

Protecting sensitive data end to end — in transit, at rest, with proper key and secret handling and data minimisation — directly limits the harm of any breach. It's the ultimate goal of application security, because breaches are about data.
