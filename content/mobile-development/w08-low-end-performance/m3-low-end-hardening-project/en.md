---
id: m3-low-end-hardening-project
lang: en
title: "Project: runs well on a 2 GB phone"
minutes: 180
outcomes:
  - "Validate the app against a low-end target."
  - "Fix performance, size and robustness issues."
  - "Produce a low-end readiness report."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Certify it for a 2 GB phone

Put the app through a **low-end readiness pass**: run it on (or emulate) a 2 GB Android phone and work a checklist — smooth scrolling, fast cold start, small size, light data/battery, graceful under low memory and bad network. Fix what fails and write it up. This is the standard our app must meet. Portfolio piece.

## Concept

A low-end readiness checklist:

- **Smoothness**: no jank scrolling the list or during the deliver flow (profile mode).
- **Cold start**: the app opens quickly; heavy init is deferred, not on the launch path.
- **Size**: split release build, trimmed assets.
- **Memory**: the app does not crash under memory pressure (large lists lazy, images sized, no leaks — watch DevTools Memory).
- **Network**: works offline, recovers from flaky signal, no retry storms, timeouts everywhere.
- **Robustness**: it does not crash on the unhappy paths (denied permission, empty data, failed sync) — the things that actually happen in the field.

Test on a constrained device/emulator (limit RAM), measure, fix the worst, re-measure. Produce `LOW-END-REPORT.md`: each item, status, finding, fix.

## Watch it done

Zainab runs on a 2 GB-constrained emulator and a cheap phone. She finds a slow cold start (DB opened synchronously on launch) and a memory spike (full-size images cached) and fixes both; confirms smooth scroll, offline resilience and no crashes on denied permissions. She writes the report: every checklist item, green or fixed, with the numbers.

## Lab

1. Run on a 2 GB phone or a RAM-constrained emulator. Work the checklist: smoothness, cold start, size, memory, network resilience, robustness on unhappy paths.
2. Fix at least the worst three issues; re-measure.
3. Write `LOW-END-REPORT.md` (item, status, finding, fix). Commit.

## Your variation

Add a tiny "low data mode" that skips loading proof thumbnails in the list (load on the details screen only), and note its memory/data effect.

## Workplace note

Certifying an app against a real low-end target — and documenting it — is exactly what responsible mobile teams do for markets like ours. A developer who can say "it runs well on a 2 GB phone, here are the numbers and the report" has the single most relevant skill for building apps that reach people here.
