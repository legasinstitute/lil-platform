---
id: m1-the-six-functions
lang: en
title: "The six CSF functions"
minutes: 150
outcomes:
  - "Describe the NIST Cybersecurity Framework 2.0 and why it is widely used."
  - "Explain the six functions."
  - "Map real activities to functions."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Speak the board's language

Our banks ask us to describe security using the NIST Cybersecurity Framework. Map the activities in `activities.csv` to the six functions so we can see where we are strong and weak.

## Concept

The **NIST Cybersecurity Framework (CSF) 2.0**, published by the US National Institute of Standards and Technology in 2024, is free, public domain and used worldwide to describe and improve cybersecurity. It is not a law or a certification; it is a common language.

**Six functions**
- **Govern (GV)**: strategy, roles, policy, risk management, supply chain risk. New in 2.0 and at the centre of the others.
- **Identify (ID)**: know your assets, risks and improvement needs.
- **Protect (PR)**: identity and access, awareness, data security, platform security, resilient infrastructure.
- **Detect (DE)**: continuous monitoring and analysing events.
- **Respond (RS)**: manage, analyse, report and contain incidents.
- **Recover (RC)**: restore systems and communicate after incidents.

Each function has **categories** with short codes (for example **PR.AA** Identity Management, Authentication and Access Control; **DE.CM** Continuous Monitoring) and **subcategories** with outcomes. NIST publishes free implementation examples and quick-start guides.

**Visual:** the wheel diagram "CSF 2.0" shows Govern at the centre and the other five functions around it.

## Watch it done

Ngozi takes F7, assessing a cloud supplier before signing: supply chain risk management sits in Govern (GV.SC) in CSF 2.0. F6, restoring the tracker from backup: Recover.

## Lab

1. Run `lil-check seed grc-g2`. Read `GRC/G2/activities.csv`.
2. Write `GRC/G2/functions.csv` (`id,function`) with `govern`, `identify`, `protect`, `detect`, `respond`, `recover`.
3. Run `lil-check grc-g2-m1`.

## Your variation

Open the CSF 2.0 document on nist.gov and find the category codes for three of the activities.

## Check

Answer the questions in this Mission's check.

## Workplace note

CSF language is used by banks, insurers, regulators and auditors around the world. GRC analysts use it daily.
