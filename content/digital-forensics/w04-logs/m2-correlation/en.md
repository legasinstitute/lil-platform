---
id: m2-correlation
lang: en
title: "Correlating events across logs"
minutes: 150
outcomes:
  - "Correlate events across multiple logs."
  - "Build a sequence of events."
  - "Spot patterns and anomalies."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Connect the events into a story

A single log shows one view; the truth emerges from correlating many. Learn to correlate events across multiple logs — by time and by identifier — to reconstruct a sequence of what happened, and to spot the patterns and anomalies that single logs hide.

## Concept

Real incidents span **multiple logs** (the firewall saw the connection, the web server saw the request, the app logged the action, the auth log saw the login). **Correlation** stitches them together — principally by **time** (aligning events, which requires handling time zones and clock skew carefully) and by **shared identifiers** (a user, an IP, a session/request ID). Correlating turns scattered entries into a **sequence of events** — a story of what happened across the system. It also reveals **patterns and anomalies** invisible in one log (a login from an unusual place followed by unusual actions). This cross-log correlation is how investigators reconstruct what actually occurred across a system.

## Watch it done

Fatmata correlates: the firewall log shows a connection from an odd IP, the auth log shows a login from it moments later, the app log shows sensitive actions by that account right after — one sequence, across three logs, aligned by time and IP. 'No single log told the story,' she says. 'Correlation did. That's how you reconstruct what really happened.'

## Lab

1. Correlate events across multiple sample logs by time and by shared identifier (user/IP/session).
2. Handle time alignment carefully (zones, skew).
3. Build a sequence of events and spot any pattern or anomaly single logs hide.
4. Commit the correlated event sequence.

## Your variation

Note one anomaly that only became visible once you correlated logs, and why a single log missed it.

## Workplace note

Correlating events across logs is how investigators reconstruct what happened across a whole system and spot the anomalies single logs hide. It's a core DFIR skill and the heart of turning scattered records into a coherent account.
