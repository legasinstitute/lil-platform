---
id: m3-service-project
lang: en
title: "Project: create and manage a systemd service"
minutes: 150
outcomes:
  - "Write a systemd unit for an app."
  - "Make it robust (restart, logging, hardening)."
  - "Verify it survives failures and reboots."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Run your own app as a service

Take an application (a script or small program) and run it properly as a systemd service: a unit file that starts it, restarts it on failure, logs via the journal, runs as a least-privilege user, and starts at boot — then prove it survives a crash and a reboot.

## Concept

Running software as a proper **systemd service** is how admins deploy long-running programs. You write a **unit file**: what to run, the **user** it runs as (least privilege, not root), **Restart=on-failure** so systemd revives it if it crashes, correct **dependencies/ordering**, and journal **logging**. Then you enable it (boot) and **verify robustness**: kill it and watch systemd restart it; reboot and confirm it comes back. Optionally add systemd **hardening** directives (restricting what the service can access). This turns 'a program I run manually' into 'a supervised, resilient, logged service' — the real deployment unit on Linux servers.

## Watch it done

Sorie writes a unit for a small app: runs as a dedicated user, Restart=on-failure, logs to the journal, enabled at boot. He kills the app — systemd restarts it in a second. He reboots — it comes back. He adds a couple of hardening directives. 'From a script you babysit to a service that looks after itself,' he says.

## Lab

1. Write a systemd unit for an application (correct ExecStart, user, dependencies).
2. Make it robust: Restart=on-failure, journal logging, least-privilege user.
3. Enable it at boot and verify it survives a crash (auto-restart) and a reboot.
4. Add one or two hardening directives; commit the unit and verification.

## Your variation

Add a resource limit (e.g. memory) to the unit and explain why limiting a service protects the rest of the system.

## Workplace note

Being able to run an application as a robust, supervised, least-privilege systemd service is core Linux deployment skill. It's how real services run reliably on Linux servers — self-restarting, logged, and contained.
