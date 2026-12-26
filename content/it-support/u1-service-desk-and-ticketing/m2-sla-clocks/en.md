---
id: m2-sla-clocks
lang: en
title: "SLA clocks"
minutes: 150
outcomes:
  - "Explain response and resolution targets."
  - "Calculate due times in business hours and around the clock."
  - "Spot breached tickets and explain what to do next."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Did we meet our targets in March?

Head office asked whether the Accra desk meets its service levels. I exported ten tickets from March. Work out when each one was due and which ones breached. Be exact: these numbers go in the monthly report.

## Concept

A **service level agreement (SLA)** is the promise IT makes to the business. It usually has two clocks per priority:
- **Response**: time until a person from IT acknowledges the ticket and starts work (not an automatic email).
- **Resolution**: time until service is restored or the request delivered.

KFL Accra's SLA:

| Priority | Response | Resolution | Clock runs |
|---|---|---|---|
| P1 | 15 minutes | 4 hours | 24 hours a day, 7 days a week |
| P2 | 30 minutes | 8 hours | Business hours |
| P3 | 4 hours | 27 business hours (3 working days) | Business hours |
| P4 | 8 hours | 45 business hours (5 working days) | Business hours |

**Business hours** are Monday to Friday, 08:00 to 17:00 (9 hours a day). The clock stops at 17:00 and starts again at 08:00 the next working day. A ticket opened outside business hours starts its clock at the next 08:00.

Example: a P2 opened Monday 16:45. Response due: 15 minutes are left on Monday, 15 more on Tuesday: **Tuesday 08:15**. Resolution: 15 minutes Monday, 7 hours 45 Tuesday: **Tuesday 15:45**.

A ticket **breaches** if the response or the resolution happened after its due time. Breaches are not about blame: they show where the desk needs staff, skills or better processes. Good desks warn before a breach (most tools show a timer) and escalate.

**Interactive:** The business hours clock. A P2 arrives on Monday at 16:45. You have 30 minutes. It is due on Tuesday at 08:15. Why?

## Watch it done

Ama takes A04: P4 opened Friday 15:00. Response 8 business hours: 2 on Friday, 6 on Monday: Monday 14:00. Resolution 45 hours: 2 Friday, 9 each Monday to Thursday (36, total 38), 7 more on Friday: Friday 12 March 15:00. Responded Monday 09:30, resolved Thursday: not breached.

## Lab

1. Open `ITS/M1/sla-clocks.csv`.
2. For each ticket calculate `response_due` and `resolve_due` (format `YYYY-MM-DD HH:MM`) and whether it `breached` (`yes` or `no`).
3. Write `ITS/M1/sla-results.csv` with columns `id,response_due,resolve_due,breached`. A spreadsheet can help, but check weekends and evenings by hand.
4. Run `lil-check its-m1-m2`.

## Your variation

For each breached ticket, write one line in `ITS/M1/breach-notes.md`: the likely cause (opened late in the day, weekend, slow first response) and one improvement.

## Check

Answer the questions in this Mission's check.

## Workplace note

SLA reports decide budgets and staffing. Desk analysts who understand the clocks can argue for an extra person on Monday mornings with numbers, not feelings.
