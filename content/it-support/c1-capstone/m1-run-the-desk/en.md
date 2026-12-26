---
id: m1-run-the-desk
lang: en
title: "Run the desk"
minutes: 600
outcomes:
  - "Handle a full week's queue on your own."
  - "Classify, prioritise, categorise and escalate correctly."
  - "Record clear actions for every ticket."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** You're on your own this week

I am at the regional meeting in Lagos all week. You run the Accra desk. The week's queue is in `ITS/CAP/queue.csv` and escalation contacts are in `escalation-contacts.md`. Handle every ticket and log what you did.

## Concept

Use everything from U1 to U8:
- **Type and priority** with the impact x urgency matrix (U1).
- **Category**: account, application, backup, hardware, mobile, network, peripheral, printer, security, software.
- **Escalate** only what is not yours: `isp`, `vendor`, `network`, `security`; otherwise `none`. Escalation does not end your job: you still own communication with users.
- **Action**: what you did or will do, specific enough that a colleague can continue (U1 writing, U2 method).
- Work **P1s first**, keep users updated, and watch the SLA clocks.

Security first: a suspicious email reaching many staff is a P1 security incident for the SOC; a lost phone needs a lock and wipe at once (U7); a leaver's account is disabled today (U6).

**Interactive:** A week on the desk. Ama is in Lagos and fifteen tickets are waiting. Sort first and then work.

## Watch it done

Ama's advice before leaving: "Sort the queue first. C01 and C14 cannot wait. Write every action as if I will read it on my phone in Lagos, because I will."

## Lab

1. Run `lil-check seed its-cap` and read the queue.
2. Write `ITS/CAP/ticket-log.csv` with columns `id,type,impact,urgency,priority,category,escalated_to,action` for all 20 tickets.
3. Run `lil-check its-cap-m1`.

## Your variation

Pick the three hardest tickets and write how you would explain the priority to an unhappy user.

## Check

Answer the questions in this Mission's check.

## Workplace note

This is what your first months in a support job look like. Keep the log for your portfolio interview: walk an employer through your decisions.
