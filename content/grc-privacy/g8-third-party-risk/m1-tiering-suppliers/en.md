---
id: m1-tiering-suppliers
lang: en
title: "Tiering suppliers"
minutes: 150
outcomes:
  - "Explain why third parties create risk."
  - "Tier suppliers by data, access and criticality."
  - "Match assessment depth to tier."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Which suppliers matter?

We have dozens of suppliers and cannot assess them all deeply. Tier the eight in `vendors.csv`.

## Concept

Suppliers handle our data, connect to our systems and run services we depend on; many breaches start at a supplier. **Third-party risk management (TPRM)**: tier, assess, contract, monitor, offboard.

**KFL tiers**
- **Critical**: holds large amounts of sensitive data **and/or** its failure stops core operations (cloud host of the tracker, payment gateway).
- **High**: sensitive personal or financial data, or privileged access to systems (payroll provider, IT contractor with admin rights).
- **Medium**: limited personal data or limited access (marketing agency with email addresses).
- **Low**: no data and no system access (cleaning, stationery).

Depth follows tier: critical = full questionnaire, evidence, contract clauses, yearly review; low = basic due diligence.

**Interactive:** Supplier tiers. KFL has 140 suppliers and one person to check them. Who gets the time?

## Watch it done

Ngozi tiers S5, the mobile money gateway: all payments pass through it: critical. S3, cleaners escorted in the server room with no system access: low.

## Lab

1. Run `lil-check seed grc-g8`. Read `GRC/G8/vendors.csv`.
2. Write `GRC/G8/tiers.csv` (`id,tier`) with `critical`, `high`, `medium`, `low`.
3. Run `lil-check grc-g8-m1`.

## Your variation

List three suppliers of an organisation you know and tier them.

## Check

Answer the questions in this Mission's check.

## Workplace note

Supply chain risk is a board-level concern; TPRM analysts are in demand in banks and telecoms.
