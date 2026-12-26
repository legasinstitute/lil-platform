---
id: m3-offline-notes-project
lang: en
title: "Project: the offline field notebook"
minutes: 180
outcomes:
  - "Integrate local storage, state and offline queue."
  - "Build a feature that is fully usable offline."
  - "Ship a standalone offline-first mini app."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** A standalone offline notebook to prove the pattern

Build a small, standalone **field notebook** app: drivers jot notes (with a stop id and time) that save instantly to the device, work with no signal, survive restarts, and queue to "sync". It is separate from the driver app so you can show the offline-first pattern cleanly. Portfolio piece.

## Concept

This is the offline-first pattern in miniature, end to end:

- **Local database** (`sqflite`) of notes is the source of truth.
- **Store** (Provider) reads/writes the database and exposes the notes and pending count.
- **Sync queue** records each new/edited note; a "Sync now" button (stubbed to succeed when online) clears it and sets "last synced".
- **UI** shows the notes, the online/offline badge, the pending count and last-sync time, and works identically offline.

Build the smallest version that genuinely does all of this, rather than a big one that half-works. You already have every piece; this assembles them into something shippable on its own.

## Watch it done

Zainab scaffolds `field_notebook`, builds the notes table, store, add/edit forms, the sync queue and a "Sync now" that (for now) just clears the queue when online and stamps the time. She adds notes offline, closes and reopens the app (still there), goes online and taps Sync (queue clears, time updates). A clean, demoable offline-first app.

## Lab

1. New Flutter app `field_notebook`. Notes have id, stop id, text, created time. Store them in `sqflite`; manage with a Provider store.
2. Add/edit notes through validated forms; every change persists and queues a sync op.
3. Show online/offline, pending count, last-sync time. A "Sync now" button clears the queue when online and updates last-sync (real server next week).
4. Test fully offline, across restarts, then "sync" when online. Commit; build a debug APK or run on a device to demo.

## Your variation

Add a tiny search over the saved notes (by stop id or text) that works entirely against the local database — instant, offline.

## Workplace note

A small app that is genuinely offline-first — instant local writes, persistence, a sync queue, honest status — is one of the most convincing things a mobile developer can show, because it proves you can build for the real conditions most users face.
