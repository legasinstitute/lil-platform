---
id: m1-measure-and-fix-jank
lang: en
title: "Measure and fix jank"
minutes: 180
outcomes:
  - "Measure frame performance and find jank."
  - "Fix common causes of dropped frames."
  - "Prove a before/after improvement."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** It stutters on a cheap phone

On your fast emulator the app is smooth; on a driver's 2 GB phone the list stutters when scrolling. That stutter ("jank") is dropped frames. Measure it honestly on a low-end profile, find the causes, fix them, and prove the improvement with numbers. Smoothness on cheap phones is a feature for us.

## Concept

Phones aim for 60 frames per second — about 16 ms per frame. Work that overruns that drops frames (**jank**). Measure, do not guess:

- Run in **profile mode** (`flutter run --profile`) on a real low-end device (or a constrained emulator) — never judge performance in debug mode, which is much slower.
- Use **DevTools** > Performance: the timeline shows slow frames; the "raster"/"UI" threads show where time goes.

Common causes and fixes:

- **Rebuilding too much**: a `setState`/notify high in the tree rebuilds everything. Scope state so only small widgets rebuild; use `const` constructors so unchanged widgets are skipped.
- **Expensive work in `build`**: no sorting, parsing or I/O in `build` — do it once, store the result.
- **Big images**: decode at display size (`cacheWidth`), not full resolution.
- **Long lists**: `ListView.builder` (lazy), not building everything.
- **Jank from heavy sync work** on the UI thread: move it off with `compute`/isolates.

Fix the biggest cost first; re-measure after each change.

## Watch it done

Zainab profiles on a throttled device: scrolling drops frames because each tile rebuilds an expensive widget and decodes a full-size proof thumbnail. She adds `const` to static widgets, scopes the store watch to the tile, and sets `cacheWidth` on thumbnails. Re-profile: smooth, no dropped frames while scrolling. Numbers, not vibes.

## Lab

1. Run the app in profile mode on a low-end device/constrained emulator. Scroll the list; use DevTools Performance to find dropped frames and their cause.
2. Make at least three fixes: add `const`s, scope rebuilds, fix image decode size, and/or move heavy work off `build`.
3. Re-measure; record before/after (dropped frames / frame times). Write a short `PERF.md`. Commit.

## Your variation

Find one expensive computation and move it to a background isolate with `compute`, confirming the UI thread stays smooth while it runs.

## Workplace note

Smoothness on low-end devices is where many apps fail the people who most need them. A developer who profiles on a real cheap phone, finds the actual cause of jank, and fixes it with measured before/after numbers builds apps that work for everyone, not just for those with flagships.
