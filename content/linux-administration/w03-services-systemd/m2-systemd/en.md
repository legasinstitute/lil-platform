---
id: m2-systemd
lang: en
title: "systemd: managing services"
minutes: 150
outcomes:
  - "Manage services with systemctl."
  - "Read service status and logs."
  - "Understand units and dependencies."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Run services the modern way

On modern Linux, services are managed by systemd. Learn to start, stop, enable and inspect services with systemctl, read their status and logs with journalctl, and understand units and dependencies — the daily reality of running services.

## Concept

**systemd** is the init system and service manager on most modern Linux. A **unit** (usually a service) describes a long-running program and how to manage it. You use **systemctl** to start/stop/restart, **enable** (start at boot) and check **status**, and **journalctl** to read a service's logs (centralised, filterable). Units declare **dependencies and ordering** (start the database before the app). Understanding systemd is non-negotiable modern admin work: it's how every service on the system is run, supervised (restarted on failure), and logged. The status + journal workflow is the first thing you do when a service misbehaves.

## Watch it done

Sorie checks a failed service: `systemctl status` shows it's dead, `journalctl -u` shows the error (a bad config line), he fixes it, restarts, and enables it to start at boot. 'status then journal,' he says. 'That workflow diagnoses nine service problems out of ten. systemd runs everything — you must be fluent in it.'

## Lab

1. Use systemctl to start, stop, restart, enable and check services.
2. Read a service's status and logs (systemctl status, journalctl -u).
3. Diagnose and fix a failed service using the status+journal workflow.
4. Commit a note on systemctl/journalctl and your diagnosis.

## Your variation

Explain the difference between 'start' and 'enable', and why a service can be running now but not come back after a reboot.

## Workplace note

systemd fluency is essential modern Linux administration — it's how every service is run, supervised and logged. The status+journal workflow is the backbone of service troubleshooting.
