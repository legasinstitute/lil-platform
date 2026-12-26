---
id: m3-connected-app-project
lang: en
title: "Project: the connected, syncing app"
minutes: 180
outcomes:
  - "Integrate API, local storage and sync into one app."
  - "Keep the app fully usable through network changes."
  - "Ship a connected offline-first driver app."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Put it together — connected and offline-first

Integrate everything: the driver app fetches deliveries from the API, works fully offline against local storage, queues changes, and syncs when signal returns — seamlessly, through going offline and back. This is the real driver app minus device features. Portfolio centrepiece-in-progress.

## Concept

This is the integration of weeks 4 and 5 into one coherent app:

- **First run**: fetch from API, store locally.
- **Every day after**: show local data instantly; refresh from API when online.
- **Every change**: write local + queue; sync in the background when online.
- **Status**: always show online/offline, pending count, last sync.

The test is an experience, not a feature list: a driver uses the app all day, loses signal for two hours making updates, regains it, and everything they did is there and synced — with no error, no loss, no thinking about it. Build and then *demonstrate* that journey.

## Watch it done

Zainab wires the store to load local-first, refresh from the API when online, queue every change, and sync on reconnect. She scripts the journey on the emulator: start online (loads), go offline (keeps working, queue grows, status shows offline + pending), make several updates, go back online (auto-syncs, queue empties, last-sync updates). Smooth, lossless, honest status throughout.

## Lab

1. Integrate the API client, local database, store and sync engine so the app is local-first, refreshes when online, queues changes and syncs on reconnect.
2. Make the status UI (online/offline, pending, last sync) correct throughout.
3. Script and run the full offline→online journey on a device/emulator; confirm nothing is lost and the app never blocks. Fix any rough edge.
4. Commit; record (or note) the journey as your demo.

## Your variation

Add a subtle "syncing…" indicator while sync runs and a brief "all synced" confirmation when it finishes, so the driver has quiet feedback without being interrupted.

## Workplace note

An app that stays useful and trustworthy straight through losing and regaining signal is the whole point of offline-first mobile work. Demonstrating that journey end to end is far more convincing to an employer than any single screen — it shows you can build for reality.
