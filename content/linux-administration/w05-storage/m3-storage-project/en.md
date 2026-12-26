---
id: m3-storage-project
lang: en
title: "Project: a storage plan for a KFL server"
minutes: 150
outcomes:
  - "Design a server's storage layout."
  - "Implement it with LVM."
  - "Plan for growth and monitoring."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Design storage that won't fail you

Design and implement a sensible storage layout for a KFL server: separate volumes for the right things (so logs can't fill the root filesystem), LVM for flexibility, room and a plan to grow, and monitoring so you're warned before a disk fills.

## Concept

Good storage design prevents whole classes of outages. You **separate** concerns onto their own logical volumes — critically, keep /var (logs) and application data off the **root filesystem**, so a runaway log fills its own volume and doesn't take the whole system down. You use **LVM** so volumes can grow, leave headroom, and set up **monitoring/alerting** on disk usage so you act before 100%. You document the layout and the growth plan. This is proactive administration: designing storage so the common failures simply can't happen, instead of fighting them at 3am.

## Watch it done

Sorie designs the KFL server's storage: root, /var, and app-data each on their own LVM volume so none can starve the others, headroom in the pool, and an alert at 80% usage. 'Separate the volumes so a full log can't kill the system, use LVM so you can grow, and get warned before it's full,' he says. 'Design out the 3am disk-full call.'

## Lab

1. Design a storage layout separating root, logs (/var) and application data onto their own LVM volumes.
2. Implement it with LVM, leaving room to grow.
3. Set up disk-usage monitoring/alerting (warn before full).
4. Document the layout and growth plan; commit it.

## Your variation

Add a rationale for each volume's size and what you'd do when one approaches full — proactive capacity thinking.

## Workplace note

A well-designed, monitored, growable storage layout prevents the common and damaging disk-full and data-loss outages. Designing storage proactively — so failures can't cascade — is a mark of a professional admin.
