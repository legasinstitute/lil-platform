---
id: m2-database-logs
lang: en
title: "Run a database and manage logs"
minutes: 150
outcomes:
  - "Run a database service."
  - "Secure and back up data."
  - "Manage logs with rotation."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Run stateful services properly

Stateful services need care. Run a database (PostgreSQL) on the server — installed, secured, with its data and access controlled — and get logging right across your services with proper rotation so logs are useful and never fill the disk.

## Concept

Running a **database** well means: install and run it as a service (W3), secure it (strong auth, listening only where needed — not the open internet), control access (least privilege, per-app users), and — looking ahead — recognise its **data** must be backed up (W9). **Logs** are the other half: services produce logs that are vital for troubleshooting but will **fill the disk** if unmanaged, so you configure **rotation** (logrotate or journald limits) — keeping recent logs useful and old ones compressed/removed. Stateful services and log management are where careless admin causes outages (full disks) and breaches (exposed databases), so doing them right matters.

## Watch it done

Sorie runs PostgreSQL: listening only locally, a least-privilege app user, strong auth. Then he sorts logs: rotation so /var/log can't fill the disk, recent logs kept readable. 'An exposed database and an unmanaged log are two classic self-inflicted disasters,' he says. 'Lock the database to least privilege, rotate the logs. Boring, essential, done right.'

## Lab

1. Install and run a database (PostgreSQL) as a service.
2. Secure it: strong auth, listen only where needed, least-privilege app user.
3. Configure log rotation across your services so logs stay useful and never fill the disk.
4. Commit the config and a note on securing data and managing logs.

## Your variation

Note what of the database must be backed up and why the running files alone aren't a safe backup — linking to next week.

## Workplace note

Running databases securely and managing logs with rotation prevent two of the most common self-inflicted server disasters: an exposed database and a disk full of logs. They're essential, daily, high-stakes admin tasks.
