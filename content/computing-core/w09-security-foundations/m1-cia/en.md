---
id: m1-cia
lang: en
title: "Confidentiality, integrity and availability"
minutes: 120
outcomes:
  - "Explain the CIA triad with workplace examples."
  - "Classify KFL information by sensitivity and identify assets and threats."
  - "Write a simple risk register entry: likelihood, impact, controls, owner."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** The insurer's questionnaire

Our cyber insurer sent a questionnaire: "List your critical information assets, the main risks to each, and your controls." I need a first draft of a risk register for KFL. Start with the basic language of security.

## Concept

Security protects three properties of information and systems:

- **Confidentiality**: only authorised people can read it. Breach example: payroll file readable by all staff (Week 2).
- **Integrity**: it is accurate and changed only by authorised people or processes. Breach example: a supplier's bank details altered in an invoice email (Digital Essentials Week 4).
- **Availability**: it is there when needed. Breach example: ransomware encrypting the shipment database, or the website down because a certificate expired (Week 4).

**Risk** = how **likely** a threat is to exploit a **vulnerability** × the **impact** on an **asset**. Rate both on a simple 1–5 scale.

- **Asset**: what you protect (customer data, the shipments database, the website, staff laptops, the courier API token).
- **Threat**: what could harm it (phishing, theft, insider misuse, power failure, a supplier outage).
- **Vulnerability**: the weakness (no MFA, no backups, shared logins, unpatched software).
- **Control**: what reduces the risk: **preventive** (MFA), **detective** (log monitoring), **corrective** (backups and restore).

**Treatment options**: reduce (add controls), avoid (stop the activity), transfer (insurance, contracts), accept (documented, by someone with authority).

**Classification** tells people how to handle information: for example **Public**, **Internal**, **Confidential** (customer and staff personal data, contracts), **Restricted** (passwords, keys, payroll).

**Visual:** the interactive "CIA in the depot" shows ten KFL incidents; drag each to Confidentiality, Integrity or Availability and see the explanation.

## Watch it done

Kwame writes the first register entry:

| Asset | Threat | Vulnerability | C/I/A | Likelihood | Impact | Risk | Controls | Owner |
|---|---|---|---|---|---|---|---|---|
| Shipments database | Ransomware | No offline backup; shared admin login | A, I | 3 | 5 | 15 | Offline daily backup, monthly restore test, unique admin logins with MFA | Kwame |

## Lab

1. Classify the 15 KFL information items in `CC/W09/info-items.csv` (Lab Kit) as Public, Internal, Confidential or Restricted, and name the CIA property most at risk for each.
2. Write a risk register `CC/W09/risk-register.csv` with at least eight entries across different assets, using the columns above. Sort by risk score.
3. For the top three risks, add one preventive, one detective and one corrective control each.
4. Run `lil-check cc-w09-m1`.

## Your variation

The owner says: "We are too small to be a target." Write a four-sentence reply using one example from this course.

## Check

Answer the questions in this Mission's check.

## Workplace note

Risk registers are the backbone of ISO 27001, insurance questionnaires and board reporting. Security work is prioritised by risk, not by fear or fashion; being able to explain risk in business terms is a core skill for every security role.
