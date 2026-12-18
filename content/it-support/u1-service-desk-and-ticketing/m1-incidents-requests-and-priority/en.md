---
id: m1-incidents-requests-and-priority
lang: en
title: "Incidents, requests and priority"
minutes: 180
outcomes:
  - "Explain what a service desk does and why it uses tickets."
  - "Tell incidents, service requests and changes apart."
  - "Set priority from impact and urgency with a matrix."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu, IT Support Lead, KFL Accra
**Subject:** Welcome to the desk: Monday's queue

Welcome to the team. Twenty tickets came in this morning and they are all marked "URGENT" by the people who sent them. Before we touch anything, sort them: what kind of ticket each one is and how important it really is. The rest of the week depends on doing this well.

## Concept

**The service desk** is the single point of contact between users and IT. Everything comes in as a **ticket**: a record with a number, the user, a description, a category, a priority, a status and a history. Tickets mean nothing is forgotten, everyone can see progress, and the team can measure and improve its work. Common tools are GLPI, osTicket, Zammad (open source), Jira Service Management, ServiceNow and Freshservice.

**Three kinds of tickets**
- **Incident**: something that worked has stopped working or got worse. "The printer jams", "I'm locked out", "the website shows an error". Goal: restore service fast.
- **Service request**: a normal request for something new, from a catalogue. "New email account", "access to a folder", "install software", "a new headset". Goal: deliver as agreed.
- **Change**: a planned change to systems that needs approval and scheduling. "Update firewall rules", "install updates on all PCs on Saturday". Goal: change safely.
(A **problem** is the unknown cause behind repeated incidents; the IT team opens problems itself. You will meet them in U2.)

**Priority = impact x urgency**
- **Impact**: how much of the business is affected. High: many people, a whole site, or a critical service (payroll, the customer website). Medium: a team or a department. Low: one person.
- **Urgency**: how soon the business is hurt. High: work has stopped or a deadline is today. Medium: work is slowed or degraded. Low: there is a workaround or no deadline.

| Impact \ Urgency | High | Medium | Low |
|---|---|---|---|
| **High** | P1 | P2 | P3 |
| **Medium** | P2 | P3 | P4 |
| **Low** | P3 | P4 | P4 |

Users always feel their own problem is urgent; your job is to judge fairly using the matrix and the facts in the ticket, then explain the priority politely. A user who cannot work at all is high urgency even if they are only one person (impact low): that gives P3, handled within hours.

**Visual:** the decision diagram "Classify and prioritise" walks one ticket through type, impact, urgency and priority.

## Watch it done

Ama takes T01: "Nobody in the Accra office can open the shared drive. Dispatch cannot print today's delivery sheets." Something that worked has stopped: **incident**. The whole office: impact **high**. Work has stopped today: urgency **high**. Priority **P1**. Next, T02, a new email account for a starter on Monday: **service request**, one person (low impact), needed by Monday (medium urgency): **P4**.

## Lab

1. Run `lil-check seed its-m1` and open `ITS/M1/tickets.csv`.
2. For every ticket decide type (`incident`, `service_request`, `change`), impact and urgency (`high`, `medium`, `low`), and priority from the matrix.
3. Write `ITS/M1/tickets-triaged.csv` with columns `id,type,impact,urgency,priority`.
4. Run `lil-check its-m1-m1`.

## Your variation

Pick three tickets where you hesitated. Write one sentence each on what extra fact from the user would have settled it, and the question you would ask them.

## Check

Answer the questions in this Mission's check.

## Workplace note

Triage is the first skill every service desk tests in interviews. A desk that prioritises well fixes the payroll before the stiff mouse wheel, and can explain why to both users.
