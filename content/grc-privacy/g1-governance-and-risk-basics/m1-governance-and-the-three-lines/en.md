---
id: m1-governance-and-the-three-lines
lang: en
title: "Governance and the three lines"
minutes: 150
outcomes:
  - "Explain governance, risk management and compliance."
  - "Describe the three lines model."
  - "Place everyday activities in the right line."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Who does what?

Welcome to KFL Group. Our new auditors asked a simple question we could not answer: who manages risk, who checks it, and who gives independent assurance? Sort the ten activities in `activities.csv` into the three lines.

## Concept

**Governance** is how an organisation is directed and controlled: the board sets direction, risk appetite and policies, and holds management to account. **Risk management** finds, assesses and treats what could stop the organisation meeting its objectives. **Compliance** makes sure it follows laws, regulations, contracts and its own policies. Together: **GRC**.

**The three lines model** (from the Institute of Internal Auditors):
- **First line**: the people who run the business and own the risks day to day: operations, finance, IT administrators, dispatch. They apply controls.
- **Second line**: specialists who set frameworks, advise, monitor and challenge: risk management, compliance, information security, data protection officer.
- **Third line**: **internal audit**, independent of management, gives assurance to the board's audit committee.
- External auditors and regulators sit outside the organisation but work with the third line.

The board's **audit committee** and **risk committee** oversee all three. Separation matters: the person who designs a control should not be the only person checking it.

**Visual:** the diagram "Three lines" shows the board, management (first and second lines) and internal audit, with reporting lines.

## Watch it done

Ngozi takes L3: the risk team sets the scoring method and challenges managers: second line. L1, the dispatch supervisor checking logs: first line, because it is part of running operations.

## Lab

1. Run `lil-check seed grc-g1` and read `GRC/G1/activities.csv`.
2. Write `GRC/G1/lines.csv` (`id,line`) with `first`, `second` or `third`.
3. Run `lil-check grc-g1-m1`.

## Your variation

Think of an organisation you know (a school, bank, church, employer). Who would be its first, second and third line for money handling?

## Check

Answer the questions in this Mission's check.

## Workplace note

Every GRC interview asks about the three lines. Being able to place real activities quickly shows you understand how assurance works.
