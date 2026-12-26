---
id: m3-field-features-project
lang: en
title: "Project: proof-of-delivery flow"
minutes: 180
outcomes:
  - "Combine capture, location and status into one flow."
  - "Make the whole flow work offline."
  - "Ship a complete field feature."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** The complete 'deliver a parcel' flow

Assemble a polished **proof-of-delivery flow**: the driver opens a delivery, marks it delivered, the app captures a photo and the location, records the time, saves it all locally, queues it to sync, and shows a clean confirmation — all working with no signal. This is the app's most important real-world action. Portfolio piece.

## Concept

This integrates week 6 into one flow against your offline-first base:

1. Driver taps "Deliver" on a delivery.
2. App captures a proof photo (permission handled) and, optionally, the location.
3. App sets status to delivered (your tested rule), stamps the time, saves photo path + location + time locally, and queues a sync op (including the photo to upload).
4. UI confirms clearly and returns to the list, which shows the delivery as delivered with its proof.

Everything works offline; the photo and data sync later. The flow should be fast and forgiving: a driver with gloves, in a hurry, on a cheap phone, must complete it in a few taps, and nothing is lost if they lose signal mid-flow.

## Watch it done

Zainab builds the flow end to end: Deliver → photo → (location) → confirm. Offline, she delivers five parcels; each gets a photo, a timestamp and a location, all saved locally and queued. Back online, they sync (photos upload). She tests the gloved-and-hurried path: three taps, clear confirmation, resilient to a mid-flow signal drop.

## Lab

1. Build the full deliver flow: mark delivered (tested rule) + proof photo + optional location + timestamp, saved locally and queued for sync (photo included).
2. Confirm clearly and update the list to show delivered + proof.
3. Make it work fully offline and resilient to interruption. Keep it to a few taps.
4. Test the whole flow offline then synced. Commit; demo it.

## Your variation

Add a "could not deliver" path (recipient absent): capture a reason instead of a photo, set an appropriate status, and queue it — real delivery apps need the failure path too.

## Workplace note

A complete, offline-capable, few-tap proof-of-delivery flow is exactly the kind of real feature field-service apps are built around. Shipping it — fast, forgiving, lossless offline — proves you can turn device capabilities into a flow that works in drivers' actual conditions.
