---
id: m3-reliability-project
lang: en
title: "Project: a backup and recovery system for KFL"
minutes: 150
outcomes:
  - "Deliver a complete backup/recovery system."
  - "Automate, monitor and document it."
  - "Prove recovery works."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Deliver provable recoverability

Deliver a complete, provable backup-and-recovery system for a KFL server: automated 3-2-1 backups, monitored so you'd know of a failure, with a documented, tested recovery procedure and a measured recovery time — the system that lets KFL survive losing a server.

## Concept

This integrates the week into a real resilience capability: **automated backups** (3-2-1, correct data, scheduled with verification from W7), **monitoring** so a failed or missed backup alerts you (not discovered at recovery time), a **documented recovery procedure** anyone could follow, and a **tested, timed recovery** proving the whole thing works within defined RPO/RTO. The deliverable is not just backups but *provable recoverability* — the ability to state, with evidence, that KFL can recover from losing this server. This is among the most valuable things an admin builds, because the day it's needed, nothing else matters.

## Watch it done

Sorie delivers the full system: automated off-site backups with a missed-backup alert, a step-by-step recovery runbook, and a test-recovery result (rebuilt and restored in 90 minutes, data verified). 'This is provable recoverability,' he says. 'Automated, monitored, documented, and tested. The day we lose a server, this is what saves KFL.'

## Lab

1. Deliver automated 3-2-1 backups of a KFL server's data with monitoring/alerting on failure.
2. Write a documented recovery procedure anyone could follow.
3. Test and time a full recovery; record the result against RPO/RTO.
4. Commit the backup system, recovery runbook and test result.

## Your variation

Add a 'restore drill' schedule — how often you'd re-test recovery — because a recovery tested once and never again slowly rots.

## Workplace note

A complete, automated, monitored, tested backup-and-recovery system is one of the highest-value things a Linux admin can build. It's provable recoverability — and on the day a server is lost, it's the only thing that matters.
