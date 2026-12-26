---
id: m3-disk-project
lang: en
title: "Project: examine a disk image for evidence"
minutes: 180
outcomes:
  - "Examine an image methodically."
  - "Recover and interpret evidence."
  - "Document findings defensibly."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Investigate a disk like a forensic examiner

Examine a practice disk image methodically for evidence of a simulated incident: explore the filesystem, recover deleted and hidden data, interpret what you find, and document your findings with the integrity and repeatability a forensic examiner must maintain.

## Concept

This is disk forensics applied. On a practice image (a prepared forensic image designed for learning, which you examine read-only), you investigate methodically: explore the filesystem and user artifacts, **recover deleted files** and examine **unallocated/slack space**, read **metadata and timestamps**, and look for the evidence relevant to the scenario (e.g. a file that shouldn't be there, activity at a suspicious time). Throughout you **maintain integrity** (read-only, hashed) and **document** every step and finding so it's repeatable and defensible. The output is findings backed by evidence from the image — the core deliverable of a disk investigation.

## Watch it done

Fatmata examines a practice image: she finds a deleted file in unallocated space, reads its metadata to place it in time, and ties it to the scenario — documenting each step so another examiner could repeat it exactly. 'Methodical, integrity preserved, every finding backed by the evidence and repeatable,' she says. 'That's an investigation, not a hunch.'

## Lab

1. Examine a practice disk image read-only, methodically exploring the filesystem and artifacts.
2. Recover deleted/hidden data and read metadata relevant to the scenario.
3. Interpret the findings and tie them to the incident.
4. Document every step and finding (repeatable, integrity-preserved); commit the report.

## Your variation

Add a timeline of the key file events you found (created/modified/accessed) — a first look at timeline analysis.

## Workplace note

Methodically examining a disk image — recovering evidence, interpreting it, and documenting it defensibly — is the core of disk forensics. It's the skill that turns a disk into an account of what actually happened.
