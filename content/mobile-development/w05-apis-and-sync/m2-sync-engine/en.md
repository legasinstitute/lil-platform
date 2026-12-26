---
id: m2-sync-engine
lang: en
title: "The sync engine"
minutes: 180
outcomes:
  - "Send queued offline changes to the server."
  - "Merge server data with local changes."
  - "Make sync safe to retry."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Make the queue actually sync

Connect the offline queue to the API: when the phone has signal, send the queued changes to the server, pull the latest deliveries, and merge them with anything still pending. It must be safe if it runs twice or fails halfway — drivers' updates must never be lost or duplicated.

## Concept

A sync engine does two directions:

- **Push**: send each queued operation to the API (`PATCH /parcels/:id`, etc.). On success, remove it from the queue. Make operations **idempotent** (safe to send twice) — e.g. "set status to delivered", not "increment" — so a retry after a flaky failure cannot double-apply.
- **Pull**: fetch the server's deliveries and **merge** into local, applying your conflict rule (last-write-wins by a timestamp) without discarding un-synced local changes still in the queue.

Run sync when connectivity returns and on a manual "Sync now". Handle partial failure: if op 3 of 5 fails, keep 3-5 queued and stop; next sync resumes. Never clear the queue except for ops the server confirmed. Show progress and errors honestly.

## Watch it done

Zainab writes `syncNow()`: push each queued op with the API, removing confirmed ones; then pull and merge, keeping any still-pending local edits. She marks three parcels offline, goes online, taps Sync: the server receives three PATCHes, the queue empties, and a pull confirms. She simulates a failure on the second op: ops 2-3 stay queued, the app reports it, and the next sync finishes them — nothing lost or doubled.

## Lab

1. Write `syncNow()`: push queued ops to the API (idempotent operations), removing only server-confirmed ones; then pull deliveries and merge with your conflict rule, preserving un-synced local changes.
2. Trigger it on reconnect and on a manual button; show progress and errors.
3. Test: queue changes offline, sync online (queue empties); simulate a mid-sync failure and confirm the remaining ops survive and finish next time. Commit.

## Your variation

Add a small backoff: if sync fails, wait and retry a couple of times before surfacing the error, so a brief signal blip self-heals.

## Workplace note

A correct, idempotent, resumable sync engine is one of the hardest and most valuable things in mobile engineering. Getting push/pull, conflict handling and partial-failure right — so no driver ever loses an update — is the feature that makes an offline-first app trustworthy.
