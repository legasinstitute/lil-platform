---
id: m2-security-monitoring
lang: en
title: "Security monitoring and intrusion detection"
minutes: 150
outcomes:
  - "Monitor for security events."
  - "Detect intrusion attempts."
  - "Respond to a security event."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** See attacks and respond

Hardening reduces risk but doesn't eliminate it, so you must watch. Set up security monitoring on a KFL server: track auth and system events, detect intrusion attempts (and block repeat offenders), and know how you'd respond to a real security event.

## Concept

Security monitoring is the watch over a hardened server. You **monitor the right events**: authentication (successful and failed logins), privilege use (sudo), and changes to critical files. You **detect and respond to attacks**: a tool like **fail2ban** watches logs and blocks IPs that repeatedly fail login (killing brute-force attempts automatically), and **file integrity monitoring** flags unexpected changes to system files (a sign of compromise). And you have a basic **response plan**: what you'd do if you saw a real intrusion (isolate, investigate, preserve evidence, recover). Monitoring turns security from 'hope nothing got in' to 'I'd see it and could respond'.

## Watch it done

Sorie sets up fail2ban — brute-force SSH attempts now get the attacker's IP blocked automatically — and file-integrity monitoring on system binaries and configs. He watches the auth log and the alerts, and writes a short response plan. 'Hardening is the wall,' he says. 'Monitoring is the guard who notices someone testing it — and the plan for if they get over.'

## Lab

1. Set up monitoring of auth and system security events.
2. Detect and auto-block intrusion attempts (e.g. fail2ban on SSH brute force).
3. Add file integrity monitoring on critical files.
4. Write a basic incident response plan; commit the setup and plan.

## Your variation

Trigger a (simulated) brute-force and show it being detected and blocked — proof the monitoring works.

## Workplace note

Security monitoring and basic intrusion detection turn a hardened server from passively defended to actively watched. Being able to detect and respond to attacks — not just hope hardening held — is essential, increasingly expected security work.
