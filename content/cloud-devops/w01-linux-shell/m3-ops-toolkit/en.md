---
id: m3-ops-toolkit
lang: en
title: "Project: a Linux ops toolkit"
minutes: 150
outcomes:
  - "Assemble a reusable toolkit."
  - "Document it for a team."
  - "Schedule and verify automation."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Build the toolkit a team would use

Assemble your scripts into a small, documented ops toolkit KFL could actually use: health-checks, backups, a system report, scheduled with cron, with a README that lets a teammate run it safely.

## Concept

A toolkit is scripts plus the discipline that makes them trustworthy: a README (what each does, how to run, what it needs), scheduling (cron) with logging so you know it ran, and verification (does the backup actually restore? does the health-check catch a real failure?). This is the mindset shift from 'I can type commands' to 'I build reliable automation others depend on' — the foundation the rest of the course automates further.

## Watch it done

Mohamed gathers his scripts into a toolkit with a README, schedules the health-check and backup via cron with logging, and proves the backup restores and the health-check actually fires on a killed service. 'Automation you haven't verified is a hope, not a tool,' he says.

## Lab

1. Assemble your scripts into a documented toolkit (health-check, backup, system report).
2. Schedule the recurring ones with cron and log their runs.
3. Verify each actually works (backup restores; health-check detects a real failure).
4. Write a README so a teammate can run it; commit the toolkit.

## Your variation

Add a single `report.sh` that produces a one-page system status (disk, memory, services, last backup) a manager could read.

## Workplace note

A verified, documented, scheduled toolkit is real operations work. It's also the base layer: everything you automate later (CI/CD, IaC, monitoring) rests on the habits you build here.
