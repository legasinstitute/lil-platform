---
id: m2-control-types
lang: en
title: "Control types"
minutes: 150
outcomes:
  - "Classify controls by function and category."
  - "Build layered defences."
  - "Spot gaps in a control set."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Do we only prevent?

Our control list seems to be all prevention. Classify the twelve controls in `controls.csv` by function and category so we can see the balance.

## Concept

**By function**
- **Preventive**: stop something happening (MFA, door locks, training, background checks).
- **Detective**: notice it happening or after (log reviews, CCTV, intrusion alerts, access reviews).
- **Corrective**: limit damage and restore (restoring backups, antivirus quarantine, fire suppression, disciplinary action).
(Also deterrent, compensating and directive controls; keep to the three main ones here.)

**By category**
- **Administrative** (managerial or procedural): policies, training, reviews, HR processes.
- **Technical** (logical): MFA, encryption, firewalls, logging tools.
- **Physical**: locks, cameras, fire systems.

A good set **layers** them (defence in depth): if prevention fails, detection notices and correction recovers.

**Interactive:** Function times category. Nine boxes for one warehouse door. See which are empty.

## Watch it done

Ngozi classifies K8, the quarterly access review: it finds wrong access after the fact: detective, administrative. K10, fire suppression: corrective, physical.

## Lab

1. Read `GRC/G5/controls.csv`.
2. Write `GRC/G5/control-types.csv` (`id,function,category`).
3. Run `lil-check grc-g5-m2`.

## Your variation

For the risk 'phishing steals passwords', list one preventive, one detective and one corrective control.

## Check

Answer the questions in this Mission's check.

## Workplace note

Control design questions are standard in GRC and audit interviews.
