---
id: m2-offline-first-design
lang: en
title: "Offline-first design"
minutes: 180
outcomes:
  - "Design an app that is useful with no network."
  - "Queue changes made offline for later sync."
  - "Show clear offline/online and sync state."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Make offline the normal case, not the error

Our drivers are offline for hours. The app must treat offline as normal: every action works immediately against local data, and changes queue up to sync later. Design the **offline-first** flow and build the local side of it (the queue and the state), ready to connect to the API next week.

## Concept

**Offline-first** means: the app always reads and writes the **local** database first, so it is instant and works with no signal. Changes the server needs to know about go into a **sync queue** (a local table of pending operations):

```dart
// on any change:
await db.update('deliveries', d.toJson(), where: 'id=?', whereArgs: [d.id]);
await db.insert('sync_queue', {'op': 'advance', 'id': d.id, 'to': d.status, 'at': now});
```

Later, when online, a sync process sends queued ops to the server and clears them (next week). Design decisions:

- **Local writes never block** on the network.
- **Conflicts**: decide a rule (last-write-wins is simplest; note it).
- **State to show the user**: online/offline, number of pending changes, last sync time — so drivers trust it.
- **Connectivity**: detect it (`connectivity_plus`) to show status and trigger sync, but never to *gate* core features.

## Watch it done

Zainab adds a `sync_queue` table. Every add/advance/note writes to `deliveries` and appends an op to `sync_queue`. The app bar shows "Offline · 3 pending" using `connectivity_plus`. With no network the driver marks five parcels delivered instantly; the queue grows to 5; nothing is lost. The queue is ready for the sync engine next week.

## Lab

1. Add a `sync_queue` table. On every change, write the local record **and** append an operation to the queue.
2. Add connectivity detection (`connectivity_plus`); show online/offline and the pending-change count in the UI.
3. Confirm every action works instantly with the network off and the queue grows. Write down your conflict rule (e.g. last-write-wins).
4. Commit.

## Your variation

Add a "Pending changes" screen listing the queued operations with their time, so a driver can see exactly what will sync — trust comes from visibility.

## Workplace note

Offline-first is a design stance, not a feature you bolt on: local-first writes, a sync queue, and honest status. Getting it right is the difference between an app drivers rely on in the field and one they curse when the signal drops — and it is a genuinely senior skill to show early.
