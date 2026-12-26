---
id: m4-knowledge-base-and-desk-handbook
lang: en
title: "Knowledge base and the desk handbook (module proof)"
minutes: 240
outcomes:
  - "Write knowledge base articles others can follow."
  - "Document how the desk works for a new colleague."
  - "Review and date documentation so it stays trusted."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Write it down once

We solve the same problems again and again, and when someone is on leave nobody knows our rules. Write three knowledge base articles for common fixes, and a short desk handbook a new colleague could follow on day one. This is your module proof.

## Concept

**Knowledge base (KB) articles** let anyone, including users themselves, solve a known problem the same way every time. KFL's template:

```
# KB-001 Printer jams on every page
## Symptoms      what the user sees, in their words
## Cause         why it happens (if known)
## Resolution    numbered steps, one action each
## Applies to    which devices, systems or offices
Last reviewed: 2027-03-15
```

Good articles: a title in the user's words, steps someone else has tested, screenshots where they help, no passwords or personal data, and a review date so stale articles can be found. Link the article in tickets you close with it.

**The desk handbook** explains how the desk works:
- **Opening hours** and how to contact the desk (portal, email, phone for P1 only).
- **Categories** used in tickets (hardware, software, account, network, printer, request).
- **Priority** matrix and **SLA** table.
- **Escalation**: when and to whom. Functional escalation (to a specialist team, for example network or the system vendor) and hierarchical escalation (to the manager, for P1s or breaches).
- **Handover**: what to write in a ticket before your shift ends.

**Interactive:** A KB article. 'Printer jams on every page' came three times this month. Write it down once and well.

## Watch it done

Ama writes KB-001 "Printer jams on every page" from ticket T07: symptoms in the finance team's words, cause (worn pickup rollers), five numbered steps, applies to "Finance laser printer, Accra", last reviewed today. She asks a colleague to follow the steps without help; one step was unclear, so she rewrites it.

## Lab

1. Write at least three articles in `ITS/M1/kb/`, named `KB-001-short-title.md` and so on, using the template exactly (Symptoms, Cause, Resolution with 3+ numbered steps, Applies to, `Last reviewed: YYYY-MM-DD`). Base them on tickets from Mission 1 (for example password reset, slow internet checks, adding a shared folder).
2. Write `ITS/M1/desk-handbook.md` (300+ words) covering opening hours, categories, priority, SLA and escalation.
3. Run `lil-check its-m1-m4`, then submit for tutor review.

## Your variation

Ask someone who is not in IT to follow one of your KB articles. Note where they got stuck and fix it.

## Check

Answer the questions in this Mission's check.

## Workplace note

Teams that write things down survive holidays, resignations and growth. A tidy KB and handbook in your portfolio shows employers you think beyond the single ticket.
