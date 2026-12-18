---
id: m2-tickets-change-and-on-call
lang: en
title: "Tickets, change records and on-call"
minutes: 120
outcomes:
  - "Write tickets and updates that others can act on."
  - "Write a change record with risk, testing and rollback."
  - "Handle an on-call incident: triage, communicate, escalate, close with a review."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Joining the on-call rota

From next month you join the on-call rota one week in four. That means tickets, change records and, sometimes, a phone call at 2 am. This week we practise the paperwork that keeps a small IT team sane, and an incident from start to finish.

## Concept

**Tickets** track every request and problem. A good ticket has: who is affected, what they see (exact error), since when, what was tried, impact and urgency. **Priority** = impact × urgency (for example P1: many people cannot work; P4: a request with no deadline). Updates say what you did, what you found and what happens next.

**Change records** (ITIL change management, simplified) are written *before* changes to live systems:

- what and why;
- risk and impact (who is affected, for how long);
- test evidence (tried on a test system?);
- schedule and communication;
- **rollback plan** (how to undo, how long it takes);
- approval (who said yes);
- result afterwards.

Standard, low-risk changes can be pre-approved; emergency changes are recorded afterwards.

**On-call and incidents**

1. **Acknowledge** the alert.
2. **Triage**: what is affected, how badly, is it getting worse?
3. **Communicate** early: a short status message to affected people and your lead ("Investigating courier sync failure, next update 02:45").
4. **Mitigate** first (restore service), investigate the root cause second.
5. **Escalate** when beyond your knowledge or authority, or when time limits pass.
6. **Close** with a **blameless post-incident review**: timeline, cause, what went well, what to improve, actions with owners.

**Visual:** the step-through "2 am: the sync fails" follows an incident from alert to review with the messages sent at each stage.

## Watch it done

Kwame shows a real-looking change record for "Upgrade the courier integration server from Ubuntu 22.04 to 24.04": risk medium, tested on a snapshot clone, Sunday 06:00–08:00, staff notified Friday, rollback by restoring the VM snapshot (20 minutes), approved by Mariama, result filled in afterwards: done 07:10, one service restarted manually, documented.

## Lab

1. Rewrite the five poor tickets in `CC/W10/tickets.md` (Lab Kit) so they can be acted on, and set a priority for each with a reason, in `CC/W10/tickets-rewritten.md`, one `## Ticket N` section per ticket.
2. Write a change record `CC/W10/change-record.md` for deploying your Week 6 `report.py` to the courier server via cron, using the template.
3. Work through the simulated incident in `CC/W10/incident-sim.md` (timed messages reveal what is happening): write your status updates at each stage, decide when to escalate, and write the post-incident review, in `CC/W10/incident-response.md`.
4. Run `lil-check cc-w10-m2`.

## Your variation

A colleague fixed a production problem at night by editing a config file directly, told nobody, and it broke something else the next morning. Which practices from this mission would have prevented the second problem?

## Check

Answer the questions in this Mission's check.

## Workplace note

Service desks and operations teams in organisations of every size use ticketing systems (Jira Service Management, ServiceNow, GLPI, Zammad) and change processes. Clear tickets, honest status updates and blameless reviews are what managers remember when deciding who to promote.
