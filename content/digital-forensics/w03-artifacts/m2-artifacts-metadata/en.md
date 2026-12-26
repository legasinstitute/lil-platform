---
id: m2-artifacts-metadata
lang: en
title: "Artifacts and metadata: the traces of activity"
minutes: 150
outcomes:
  - "Analyse system and app artifacts."
  - "Read and interpret metadata."
  - "Reconstruct user activity."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Read the traces users leave

Systems record a huge amount about what users did — in artifacts and metadata most people never see. Learn to find and interpret these traces (browser history, recent files, logs of activity, file metadata) to reconstruct what happened on a system.

## Concept

Every system is full of **artifacts** that record activity: browser history and downloads, recently-opened files, command history, application logs, account activity, and rich **metadata** on files (timestamps — created/modified/accessed, authorship, device info in photos). These are the traces of what a user actually did. A forensic examiner knows where these artifacts live and how to interpret them — e.g. correlating file timestamps and activity logs to show a sequence of actions. Interpreting artifacts is how you turn a static disk into a narrative of events. It requires care: timestamps can be misleading (time zones, tampering), so you corroborate across sources.

## Watch it done

Fatmata reconstructs a user's activity from artifacts: recent files show what was opened, metadata timestamps place it in time, and an application log corroborates it. She notes a timestamp that doesn't fit — possible tampering — and corroborates against another source. 'Artifacts are the story of what someone did,' she says. 'Read them carefully, and corroborate — a single timestamp can lie.'

## Lab

1. Find and analyse artifacts on a practice system/image (recent files, history, activity logs, file metadata).
2. Interpret them to reconstruct user activity.
3. Corroborate findings across multiple artifacts; note any that conflict.
4. Commit an activity reconstruction with the artifacts it rests on.

## Your variation

Explain why you corroborate a timestamp across sources rather than trusting one, with an example of how a timestamp could mislead.

## Workplace note

Interpreting artifacts and metadata turns a disk into an account of what a user did. Knowing where the traces are and how to read them — carefully, with corroboration — is central to reconstructing events in any investigation.
