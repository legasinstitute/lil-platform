---
id: m0-onboarding-to-the-kfl-soc
lang: en
title: "Onboarding to the KFL SOC"
minutes: 240
outcomes:
  - "Work to a SOC's rules of engagement, shift pattern and escalation matrix."
  - "Use a shared context file and handovers to keep continuity across shifts."
  - "Understand how the residency is assessed and recorded."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Welcome to the SOC rota

For the next four weeks you are a Tier 1/2 analyst in the KFL Security Operations Centre. Real-world rhythm: shifts, queues, handovers, check-ins, a weekly incident and a weekly improvement. Read the runbook below before your first shift on Monday.

## The residency

The Enterprise Residency is four weeks of supervised SOC work. By default it runs in the **simulated KFL SOC**: a fictional enterprise with its own offices, an acquired company, cloud accounts, alerts, incidents and people, supervised by LIL tutors acting as shift leads. Where LIL has a signed agreement with a host organisation, some learners may instead (or also) complete supervised work there; host places are announced only when confirmed, and the same record format is used.

## SOC runbook (summary)

- **Shift**: about 6 hours, Monday to Friday; log on/off times in your hours log.
- **Queue order**: P1 first, then by severity and age. Never leave a P1 unacknowledged at handover.
- **Escalation matrix**: P1 to the shift lead immediately and declare if SEV-1/2 criteria are met; P2 within the hour; HR-related cases (insiders) to the shift lead only, never discussed in open channels.
- **Rules of engagement**: you investigate with read-only access; containment actions are recommended in writing and approved by the shift lead.
- **Context**: `SOC/RES/context.md` lists approved changes, special situations and environment facts. Check it for every alert that looks authorised.
- **Handover**: every shift ends with open items, owner, next step and anything the next analyst must watch.
- **Confidentiality**: treat residency data as confidential, even though it is fictional; this is practice for real workplaces.

## Assessment

Each week: `lil-check soc-res-wN` (triage, shift log, incident, detection) plus a tutor review of judgement and professionalism. At the end: the **residency record** (Mission 5) with at least 120 logged hours, signed off by your supervisor.

## Lab

1. Run `lil-check seed soc-res` and read `SOC/RES/context.md`.
2. Create `SOC/RES/record/hours.csv` (`date,start_utc,end_utc,hours,activity`) and log this onboarding.
3. Write down three questions for your shift lead's first check-in.
