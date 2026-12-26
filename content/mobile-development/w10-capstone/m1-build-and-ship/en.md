---
id: m1-build-and-ship
lang: en
title: "Capstone part 1: build, test, harden, release"
minutes: 480
outcomes:
  - "Integrate the whole course into one shipped app."
  - "Meet a low-end, offline-first definition of done."
  - "Produce an installable, tested, hardened app."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Ship the driver app — all of it

This is it. Take everything and ship the complete **KFL driver app**: a driver logs in, sees their deliveries, works entirely offline, marks parcels delivered with a photo and location, and everything syncs when signal returns — tested, fast on a 2 GB phone, and built as a signed, installable release. This is the centre of your portfolio.

## Concept

Judge the app against a **definition of done**, not a feature list. It must:

- **Work**: log in (or a driver profile), list deliveries, view details, mark delivered with proof photo + location + time, add a delivery, edit notes — the real flows.
- **Be offline-first**: everything works with no signal against local storage; changes queue and sync on reconnect, with honest online/offline/pending/last-sync status, losing nothing (weeks 4-5).
- **Use device features** responsibly: camera for proof, one-off location, sensible notifications, permissions handled (week 6).
- **Be tested**: unit, widget and integration tests (deliver + offline→sync) green via `flutter test` (week 7).
- **Run well on a 2 GB phone**: smooth, small split release, light on data/battery, no crashes on unhappy paths (week 8).
- **Be a real release**: signed build, version, icon, no secrets committed; store-readiness materials (week 9).

Plan first; cut scope to a version that is genuinely done rather than a big one that half-works. Start from your driver-app repo — this is the integration and finishing of what you have built all course.

## Watch it done

You build this one. Everything you need you have already built in the weekly projects; the capstone is assembling, finishing and hardening it into one shipped app.

## Lab

1. Plan: write the flows you will ship and your definition of done; cut scope to fit two weeks.
2. Integrate your screens, state, local storage, sync, device features and tests into one coherent app covering the core flows.
3. Run the full checklist: offline-first journey, device features, tests green, low-end performance, signed release, no secrets.
4. Build a signed release; install it on a device (ideally a real cheap phone). Tag a release; ensure tests are green.
5. Commit everything; put install instructions, screenshots and the definition-of-done status in the README.

## Your variation

Add one feature of your own that is not in the brief (a route map of the day's stops, a daily summary, a dark mode) — something that makes the app yours and gives you something distinctive to talk about.

## Workplace note

A complete, offline-first, tested app that runs well on a cheap phone and installs as a signed release — that you built and can explain end to end — is the strongest thing a junior mobile developer can show. This is not an exercise any more; it is a product, and proof you can build for the people who need it most.
