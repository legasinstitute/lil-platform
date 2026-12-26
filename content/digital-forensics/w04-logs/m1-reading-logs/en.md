---
id: m1-reading-logs
lang: en
title: "Reading and understanding logs"
minutes: 120
outcomes:
  - "Read common log formats."
  - "Find relevant events in logs."
  - "Interpret what logs record."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Make sense of the logs

Logs are often the richest record of what happened on a system or service — if you can read them. Learn the common log types and formats, how to find the relevant events among the noise, and how to interpret what a log entry actually tells you.

## Concept

Systems and applications produce **logs** — timestamped records of events (logins, errors, requests, actions). Forensically they're gold: they often directly record who did what, when. The skills: know the **common logs** (system auth logs, web server access/error logs, application logs) and their formats, **find relevant events** among huge volumes (filter by time, user, event type — your shell/pipeline skills apply), and **interpret** entries correctly (what does this entry actually prove? a login success, a failed attempt, an action). Logs can be incomplete or manipulated, so you read them critically and corroborate. Being able to extract the story from logs is one of the most useful investigative skills.

## Watch it done

Fatmata reads an auth log: she filters to the relevant time window, finds a successful login after several failures (a possible brute-force success), and interprets exactly what each entry proves. 'Logs often tell you directly who did what and when,' she says. 'The skill is finding the relevant entries in the noise and knowing precisely what each one proves — and what it doesn't.'

## Lab

1. Read common log types (auth, web server, application) and their formats.
2. Find the relevant events in a sample log among the noise (filter by time/user/type).
3. Interpret entries correctly: state exactly what each proves.
4. Commit a note on reading and interpreting the logs.

## Your variation

Explain why a gap in a log, or a log that's been cleared, is itself evidence worth noting.

## Workplace note

Reading and interpreting logs is one of the most useful investigative skills — logs often directly record what happened. An examiner who can find and correctly interpret the relevant entries extracts the story that logs hold.
