---
id: m1-ai-risk-tiers
lang: en
title: "AI risk tiers"
minutes: 150
outcomes:
  - "Explain risk-based AI regulation."
  - "Classify AI uses by risk tier."
  - "Know what each tier requires."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Which AI uses are risky?

Teams want to use AI for hiring, credit, chat and routing. Some of our customers are in the EU. Classify the eight uses in `ai-uses.csv` using the EU AI Act's risk tiers.

## Concept

The **EU AI Act** (Regulation 2024/1689), in force since 2024 with obligations phasing in over several years, takes a **risk-based** approach. It applies to AI systems placed on the EU market or whose output is used in the EU, so it matters to African companies with EU customers. Its tiers (simplified):
- **Prohibited**: unacceptable uses, such as social scoring of people by public authorities, manipulation that exploits vulnerabilities of children or other groups, and some uses of real-time remote biometric identification.
- **High risk**: uses in areas such as employment (CV screening, promotion), access to credit, education and exams, critical infrastructure and essential services. Need risk management, data quality, documentation, human oversight, accuracy and logging.
- **Limited risk** (transparency): chatbots must disclose that people are talking to AI; AI-generated or manipulated content (deepfakes) must be labelled.
- **Minimal risk**: most other uses (spam filters, route optimisation); voluntary codes.

Other approaches: national AI strategies and data protection rules in African countries; the **African Union Continental AI Strategy** (2024). Check current status before relying on any of these.

**Interactive:** The AI Act tiers. Four AI ideas at KFL. The same technology, but the law asks what it does to people.

## Watch it done

Ngozi classifies U1, a CV-screening tool ranking applicants: employment: high risk. U2, the website chatbot: limited, it must say it is AI.

## Lab

1. Run `lil-check seed grc-g9`. Read `GRC/G9/ai-uses.csv`.
2. Write `GRC/G9/ai-tiers.csv` (`id,tier`) with `prohibited`, `high`, `limited`, `minimal`.
3. Run `lil-check grc-g9-m1`.

## Your variation

Find whether your country has an AI policy or strategy and summarise it in three sentences.

## Check

Answer the questions in this Mission's check.

## Workplace note

AI governance is a new, fast-growing GRC specialty; organisations need people who can classify and control AI uses.
