---
id: m3-software-project
lang: en
title: "Project: a reproducible application server build"
minutes: 150
outcomes:
  - "Build a complete server setup as code."
  - "Make it reproducible and documented."
  - "Verify a rebuild."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Build a rebuildable server

Build a complete KFL application server setup as code: the OS packages, the application and its dependencies, the services, and the configuration — all scripted, documented, and proven to rebuild identically. A server an admin could recreate from the repo alone.

## Concept

This integrates the week: a full server definition — the packages, the application and its runtime, the systemd services (W3), the users/permissions (W2), and the configuration — all captured as a **reproducible, documented build**. The test is real: from a fresh machine and your repo alone, you can stand up the complete, working server. You document it so another admin understands and can extend it. This is infrastructure-as-code thinking applied to a single server, and it's the standard that makes servers maintainable, recoverable and trustworthy rather than fragile hand-built boxes.

## Watch it done

Sorie captures the whole KFL app server as code: packages, app, services, users, config, all scripted and documented. He rebuilds it on a fresh VM from the repo — identical and working. 'A server I can recreate from the repo in minutes,' he says. 'That's the difference between a professional setup and a fragile box held together by memory.'

## Lab

1. Capture a complete KFL app server as code: packages, application, services, users, config.
2. Make it reproducible and documented for another admin.
3. Verify: rebuild the whole server on a fresh machine from the repo alone.
4. Commit the full build and documentation.

## Your variation

Add a 'disaster recovery' note: how long a full rebuild takes and what, if anything, isn't captured (data) and must be backed up separately — linking to the backups week.

## Workplace note

A complete, reproducible, documented server build is professional-grade administration: it makes a server maintainable, replicable and recoverable. It's the single-server foundation of everything the reliability and capstone weeks build on.
