---
id: m2-present-and-defend
lang: en
title: "Capstone part 2: present and defend"
minutes: 180
outcomes:
  - "Write a clear README and architecture note."
  - "Record a demo on a real device."
  - "Explain and defend your decisions."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Now show it and defend it

A shipped app you cannot explain is half its value. Write it up, record a demo on a real (or emulated) phone including the offline journey, and defend your key decisions the way you would in an interview. This turns the app into something that gets you hired.

## Concept

Three deliverables:

- **README**: what the app is, how to install the APK, the stack, the main features, and the definition-of-done status — the first thing anyone reads.
- **Architecture note** (`ARCHITECTURE.md`): the layers (UI, state/store, local database, sync, API), how a change flows from a tap to local storage to the server, where permissions and secrets sit. One page, a diagram helps.
- **Demo**: a 3-5 minute screen recording on a device showing the real flows — and crucially the **offline journey**: go offline, deliver parcels, go online, watch it sync. Show it working.

Then defend decisions: why Flutter, why offline-first (and how the sync/conflict rule works), how you kept it fast on a 2 GB phone, how proof-of-delivery data is handled and protected, what you would do with more time. Interviewers care about your grasp of the trade-offs.

## Watch it done

Zainab records a 4-minute demo including the offline→online sync journey, writes a one-page architecture note (UI → store → local DB → sync → API) and a README with install steps and screenshots. In a mock review she answers "what happens to a delivery marked offline?" (saved locally, queued, synced on reconnect, last-write-wins), "how is proof data protected?" (on device, synced to KFL, declared in Data Safety), and "what would you improve?" (background sync, more integration tests).

## Lab

1. Finish the README: install instructions, stack, features, definition-of-done status.
2. Write `ARCHITECTURE.md`: layers, how a change flows tap → local → sync → server, where permissions/secrets sit (diagram a plus).
3. Record a 3-5 minute demo on a device, including the offline→online sync journey; link it from the README.
4. Prepare answers to five likely questions (offline-first/sync, performance on low-end, data/privacy, testing, trade-offs). Commit.

## Your variation

Write a short "what I'd do next" section: your top three improvements with a sentence of reasoning each — it shows maturity.

## Workplace note

Mobile developers get hired by showing a working app on a real phone, explaining how it is built, and talking honestly about trade-offs — especially the offline-first and low-end decisions that matter here. A clear README, a one-page architecture note, a demo of the offline journey, and confident answers are the package that gets the interview and the offer.
