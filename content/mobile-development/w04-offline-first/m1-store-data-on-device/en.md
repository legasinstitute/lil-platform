---
id: m1-store-data-on-device
lang: en
title: "Store data on the device"
minutes: 180
outcomes:
  - "Persist simple settings and structured data locally."
  - "Choose the right local store for the job."
  - "Load saved data on app start."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Don't lose the driver's work

Right now the app forgets everything when it closes, and a driver with no signal loses their updates. Store deliveries **on the device** so they survive restarts and work with no network. This is the start of offline-first — the single most important thing for our users.

## Concept

Three local stores, by job:

- **`shared_preferences`**: tiny key-value settings (the driver's name, a theme). Not for lists of records.
- **A local database** for structured data — **`sqflite`** (SQLite on the device) or **`drift`** (typed SQL) or **`hive`**/**`isar`** (fast NoSQL). For a list of deliveries you want a database, not preferences.
- **Files** for blobs (photos — later).

Using `sqflite`: open a database, create a table, and read/write rows (the SQL you learned in Computing Core, on the phone):

```dart
final db = await openDatabase('kfl.db', version: 1, onCreate: (db, v) =>
  db.execute('CREATE TABLE deliveries(id TEXT PRIMARY KEY, city TEXT, status TEXT, note TEXT)'));
await db.insert('deliveries', d.toJson(), conflictAlgorithm: ConflictAlgorithm.replace);
final rows = await db.query('deliveries');            // List<Map> -> Delivery.fromJson
```

On app start, **load** from the database into your store; on every change, **write** to the database. The database is the source of truth that survives offline and restarts.

## Watch it done

Zainab adds `sqflite`, opens the db, and makes the `DeliveryStore` load from it on start and write on every change (add, advance, note). She adds a delivery, kills the app, reopens it — the delivery is still there. She turns off Wi-Fi and airplane-modes the phone; the app works exactly the same, because it reads and writes locally.

## Lab

1. Add `sqflite` (and `path`). Create a `deliveries` table; write a small data layer (open, insert/upsert, query, update).
2. Make your `DeliveryStore` load deliveries from the database on start and persist every change (add, advance, edit note).
3. Save a `shared_preferences` setting too (e.g. the driver's name).
4. Test persistence: add/change data, fully close the app, reopen — data is still there. Test with the network off. Commit.

## Your variation

Add a "last synced" timestamp in `shared_preferences`, set it when you (pretend to) sync, and show it on the profile screen — you will wire real sync next week.

## Workplace note

Local persistence is what separates a toy from a usable mobile app, and in low-connectivity markets it is non-negotiable. Choosing the right store (preferences for settings, a database for records) and making the device the source of truth is the heart of building for real users.
