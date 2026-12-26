---
id: m2-breaches-and-rights
lang: en
title: "Breaches and rights"
minutes: 180
outcomes:
  - "Decide when a personal data breach must be reported."
  - "Draft a regulator notification."
  - "Handle data subject requests."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Six incidents this quarter

Six incidents involved personal data (`breaches.csv`). Decide which must be reported to a regulator, and draft the notice for X2.

## Concept

A **personal data breach** is a security incident leading to loss, destruction, alteration, unauthorised disclosure of or access to personal data.

**Reporting**: under GDPR and Nigeria's NDPA, the controller notifies the regulator **within 72 hours** of becoming aware of a breach **likely to result in a risk** to people's rights and freedoms; people themselves are told without undue delay when the risk is **high**. Kenya also uses 72 hours. Other laws differ; check each. Not every incident must be reported: strong encryption with the key safe, or trivial exposure, usually means low risk. **Always record** every breach and the reasoning internally.

**Notice contents**: what happened and when; categories and approximate numbers of people and records; likely consequences; steps taken and planned; contact point (the DPO).

**Data subject rights** (common across laws): access, correction, deletion, objection, portability (GDPR), and complaints to the regulator. Respond within the legal deadline (one month under GDPR, extendable in some cases); verify identity first.

**Interactive:** Report or record?. Three incidents on one Monday. The clock of 72 hours may already be running.

## Watch it done

Ngozi decides X1: stolen laptop, disk encrypted, key safe: low risk: record, no report. X2: 900 staff salaries and bank details sent to an outside company: report within 72 hours and tell staff.

## Lab

1. Read `GRC/G7/breaches.csv`.
2. Write `GRC/G7/breach-decisions.csv` (`id,notify_regulator`) with `yes` or `no`.
3. Draft `GRC/G7/breach-notice.md` for X2: what happened, data affected, steps taken, contact, and when it is sent relative to the 72-hour clock.
4. Run `lil-check grc-g7-m2`.

## Your variation

Write the short message KFL would send to the affected staff in X2.

## Check

Answer the questions in this Mission's check.

## Workplace note

Breach decisions are made under time pressure. Analysts who know the rules and keep good records protect people and the organisation.
