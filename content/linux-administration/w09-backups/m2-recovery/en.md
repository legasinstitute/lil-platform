---
id: m2-recovery
lang: en
title: "Disaster recovery and resilience"
minutes: 150
outcomes:
  - "Plan disaster recovery."
  - "Define RPO and RTO."
  - "Make a server recoverable."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Plan for the worst day

When a server dies, how fast can you bring it back, and how much data could you lose? Plan disaster recovery for a KFL server: define your recovery objectives, and ensure the server can actually be rebuilt and restored within them.

## Concept

Disaster recovery turns 'the server is gone' from catastrophe into procedure. Two numbers frame it: **RPO** (recovery point objective — how much data loss is acceptable, which your backup frequency determines) and **RTO** (recovery time objective — how fast you must be back, which your rebuild+restore speed determines). You make a server recoverable by combining your **reproducible build** (W4 — rebuild the server as code) with your **tested backups** (W9.1 — restore the data), so recovery is: rebuild the server, restore the data, verify. You **document and ideally time** the full recovery, so you know your real RTO rather than hoping. Planning and testing recovery is what makes resilience real.

## Watch it done

Sorie plans KFL's DR: RPO of one hour (hourly backups), RTO of two hours. He tests it — rebuilds the server from code, restores the latest backup, verifies — and times it: 90 minutes, within RTO. 'Now I don't hope we can recover,' he says. 'I know we can, in under two hours, losing at most an hour of data. That's resilience you can state and prove.'

## Lab

1. Define RPO and RTO for a KFL server and explain what determines each.
2. Make the server recoverable: reproducible rebuild (W4) + tested restore (W9.1).
3. Test and time a full recovery (rebuild + restore + verify).
4. Document the DR plan and your measured recovery time; commit it.

## Your variation

Note the gap, if any, between your target RTO/RPO and what you actually measured, and what you'd change to close it.

## Workplace note

Being able to plan, execute and time a real disaster recovery — with stated RPO/RTO — is what turns 'we have backups' into 'we can recover, this fast, losing at most this much'. It's the difference between hoping and knowing.
