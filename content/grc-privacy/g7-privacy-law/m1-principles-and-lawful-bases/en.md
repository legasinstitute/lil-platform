---
id: m1-principles-and-lawful-bases
lang: en
title: "Principles and lawful bases"
minutes: 180
outcomes:
  - "Explain the core data protection principles."
  - "Choose the lawful basis for processing."
  - "Know which laws apply in KFL's countries."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Is this lawful?

We operate in four countries and serve EU customers too. Decide the lawful basis for eight processing activities (`processing.csv`) and the principle at stake in seven problems (`principle-cases.csv`).

## Concept

**Which laws?** (summaries; always check current official texts)
- **EU GDPR** (2016/679): applies to organisations in the EU and to those offering goods or services to people in the EU.
- **Nigeria**: Data Protection Act 2023, regulator the Nigeria Data Protection Commission (NDPC).
- **Ghana**: Data Protection Act 2012 (Act 843), Data Protection Commission.
- **Kenya**: Data Protection Act 2019, Office of the Data Protection Commissioner.
- **South Africa**: Protection of Personal Information Act (POPIA), Information Regulator.
- **Sierra Leone**: no general data protection law in force as of late 2026; a Data Protection and Right to Access Information Bill passed second reading in Parliament in November 2026. The ECOWAS Supplementary Act on personal data (2010) and sector rules apply meanwhile. Check the current status before relying on this.

**Principles** (shared by most laws): **lawfulness, fairness and transparency**; **purpose limitation**; **data minimisation**; **accuracy**; **storage limitation**; **integrity and confidentiality** (security); **accountability** (be able to show compliance).

**Lawful bases** (GDPR names; African laws are similar): **consent** (freely given, specific, can be withdrawn), **contract** (needed to perform a contract with the person), **legal_obligation**, **vital_interests** (life or death), **public_task**, **legitimate_interests** (balanced against the person's rights).

**Interactive:** Six lawful bases. Why may KFL use somebody's data? Six reasons, and consent is not always the best one.

## Watch it done

Ngozi takes B4: warehouse CCTV against theft, with signs and short retention: legitimate_interests, after a balancing test. B3: a newsletter people signed up for: consent.

## Lab

1. Run `lil-check seed grc-g7`. Read `processing.csv` and `principle-cases.csv`.
2. Write `GRC/G7/lawful-bases.csv` (`id,basis`): `consent`, `contract`, `legal_obligation`, `vital_interests`, `public_task`, `legitimate_interests`.
3. Write `GRC/G7/principles.csv` (`id,principle`): `transparency`, `purpose_limitation`, `data_minimisation`, `accuracy`, `storage_limitation`, `integrity_and_confidentiality`, `accountability`.
4. Run `lil-check grc-g7-m1`.

## Your variation

Find the official website of the data protection authority in your country (or note that none exists yet). What is its latest guidance?

## Check

Answer the questions in this Mission's check.

## Workplace note

Privacy roles (data protection officer, privacy analyst) are growing fast across Africa as new laws take effect.
