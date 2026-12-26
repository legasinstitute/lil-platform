---
id: m1-capstone-build
lang: en
title: "Capstone part 1: build and operate a production-grade server"
minutes: 240
outcomes:
  - "Provision a complete server to standard."
  - "Secure, serve, back up and monitor it."
  - "Make it reproducible and operable."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Build the whole server, to standard

Provision, configure, secure and operate a complete production-grade KFL server bringing together the whole course: a reproducible build, least-privilege access, a running application stack with TLS, secured data, tested backups and recovery, hardening, monitoring, and full documentation. The server an admin would be proud to hand over.

## Concept

The capstone is the whole discipline in one server. You deliver: a **reproducible build** (W4, so it can be rebuilt/recovered); **least-privilege users and access**, key-only SSH and a default-deny firewall (W2, W6); a **running application stack** — app as a hardened systemd service behind nginx with TLS, plus a secured database (W3, W8); sensible **storage** with LVM and separation (W5); **automated operations** and verified scheduling (W7); **tested backups and a timed recovery** (W9); **hardening and security monitoring** to a defensible standard (W10); and **documentation** — a runbook so another admin can operate, recover and extend it. It's a genuine production-grade server, built and operated to professional standard.

## Watch it done

Sorie builds the capstone server: reproducible from code, locked-down access, the KFL app stack over TLS, secured database, LVM storage, automated ops, tested backups with a 90-minute recovery, hardened and monitored, fully documented. 'Every piece of the course, in one server I'd happily hand to any admin,' he says. 'Now defend it.'

## Lab

1. Provision a complete production-grade KFL server integrating the whole course (build, access, stack, storage, ops, backups, hardening, monitoring).
2. Make it reproducible, recoverable (tested), secured to a defensible standard, and monitored.
3. Document it fully (runbook: operate, recover, extend).
4. Commit the full build, configs, automation and documentation.

## Your variation

Add one production-grade extra beyond the brief (e.g. an uptime check with alerting, or a staging rebuild) and show its value.

## Workplace note

A complete, reproducible, secured, backed-up, monitored, documented production-grade server is the centrepiece that proves you can do real Linux administration end to end — not individual skills, but a whole system operated to professional standard.
