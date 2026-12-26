---
id: m1-the-management-system
lang: en
title: "The management system"
minutes: 150
outcomes:
  - "Explain what an ISMS is and how certification works."
  - "Name the purpose of clauses 4 to 10."
  - "Map activities to clauses."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** A customer wants ISO 27001

Our biggest customer prefers suppliers certified to ISO/IEC 27001. Before we decide, the team needs to understand the management system. Map the activities in `activities.csv` to clauses 4 to 10.

## Concept

**ISO/IEC 27001:2022** is the international standard for an **information security management system (ISMS)**: a way of managing information security risks continually. Organisations can be **certified** by an accredited certification body after a two-stage audit, then surveillance audits yearly and recertification every three years. The standard is copyrighted; LIL describes it in its own words and you should buy or borrow the official text for real work.

**Clauses 4 to 10** (the requirements):
- **4 Context**: issues, interested parties and their requirements, ISMS scope.
- **5 Leadership**: top management commitment, policy, roles.
- **6 Planning**: risk assessment and treatment, objectives, planning changes.
- **7 Support**: resources, competence, awareness, communication, documented information.
- **8 Operation**: carry out risk assessments and the treatment plan.
- **9 Performance evaluation**: monitoring, internal audit, management review.
- **10 Improvement**: nonconformity, corrective action, continual improvement.

This follows **Plan-Do-Check-Act**. Annex A lists reference controls (G3 Mission 2). **ISO/IEC 27002** gives guidance on those controls.

**Interactive:** Plan, Do, Check, Act. ISO 27001 is a circle and not a checklist. Follow KFL's lost laptops round it once.

## Watch it done

Ngozi maps C6, internal audit and management review: clause 9, performance evaluation. C8, defining the scope: clause 4.

## Lab

1. Run `lil-check seed grc-g3`. Read `GRC/G3/activities.csv`.
2. Write `GRC/G3/clauses.csv` (`id,clause`) with the clause number 4 to 10.
3. Run `lil-check grc-g3-m1`.

## Your variation

Find the public ISO page for 27001 and note what it says about who certifies organisations.

## Check

Answer the questions in this Mission's check.

## Workplace note

ISO 27001 projects need people who understand the management system, not just the controls. It is one of the most requested GRC skills.
