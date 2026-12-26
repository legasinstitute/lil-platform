---
id: m2-joiners-movers-leavers
lang: en
title: "Joiners, movers and leavers"
minutes: 180
outcomes:
  - "Turn HR changes into account actions."
  - "Grant and remove access through groups."
  - "Time leaver actions correctly."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** This week's HR changes

HR sent four changes (`hr-changes.csv`). Work out the account actions for each, using our department groups (Finance-RW, Ops-RW, HR-RW; everyone is also in Staff).

## Concept

**Joiner, mover, leaver (JML)** is the process that keeps access matched to people's jobs.

- **Joiner**: create the account before the start date, add the department group and **Staff**, set MFA at first sign-in, prepare the device. Access is approved by the line manager.
- **Mover**: add the new department's group and **remove the old one** on the move date. Forgetting removal is how people collect access over years ("privilege creep").
- **Leaver**: on the last working day (or immediately for dismissals), **disable** the account, remove group memberships, revoke MFA devices and sessions, recover equipment, and hand over mailbox or files to the manager. Delete later, after the retention period.

**Evidence**: every action is a ticket that links to the HR request and the approval. Auditors check that leavers were disabled on time.

**Interactive:** Joiner, mover, leaver. Follow Kofi through four years at KFL. Who tells whom, and what happens to his keys?

## Watch it done

Ama takes H3: Kofi moves from Operations to Finance on 21 April. Action: move; add Finance-RW; remove Ops-RW; Staff stays. She schedules it for the move date.

## Lab

1. Read `ITS/M6/hr-changes.csv` and `accounts.csv`.
2. Write `ITS/M6/jml-actions.csv` (`id,action,groups_add,groups_remove`): action `create`, `move` or `disable`; groups separated by `;`.
3. Run `lil-check its-m6-m2`.

## Your variation

Write the checklist IT should follow on a leaver's last day, in order.

## Check

Answer the questions in this Mission's check.

## Workplace note

JML done well is invisible; done badly it is an audit finding or a data leak. Organisations trust people who run it precisely.
