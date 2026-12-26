---
id: m3-reliability-project
lang: en
title: "Project: an operations handbook for the KFL stack"
minutes: 150
outcomes:
  - "Produce runbooks and an on-call guide."
  - "Make the system operable by anyone."
  - "Test the handbook against a real scenario."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Make the stack runnable by the whole team

Produce the operations handbook for your KFL stack: runbooks for common tasks and failures, an on-call guide, the SLOs and alerts, and the incident procedure — then prove it works by having it (not your memory) carry you through a simulated incident.

## Concept

An operations handbook is what lets a service be run by the team, not just its author. It contains **runbooks** (step-by-step procedures for common operations and known failure modes — deploy, roll back, restart, scale, 'what to do when alert X fires'), an **on-call guide** (how to respond, escalate, communicate), the **SLOs and alerts**, and the **incident procedure**. The test of a handbook is operational: can someone follow it through a real scenario without insider knowledge? You prove yours by running a simulated incident using only the handbook. This is the documentation that makes reliability a team property, not a personal one.

## Watch it done

Mohamed writes runbooks for the common failures (keyed to his W8 alerts), an on-call guide, and gathers the SLOs and incident procedure into one handbook. Then he runs a simulated incident using only the handbook — and it carries him through. 'If it only works because I remember things,' he says, 'it doesn't work. The handbook has to.'

## Lab

1. Write runbooks for common operations and known failure modes (keyed to your alerts).
2. Write an on-call guide and gather SLOs, alerts and the incident procedure into one handbook.
3. Test it: run a simulated incident using only the handbook, not your memory.
4. Fix any gaps the test revealed; commit the handbook.

## Your variation

Add a 'new on-call engineer' checklist — what someone needs to know and have access to before their first shift.

## Workplace note

An operations handbook that a non-author can actually run the system from is what makes reliability a durable team capability. It's also what lets you take a holiday without the service being at risk.
