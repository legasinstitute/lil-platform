---
id: m2-size-battery-data
lang: en
title: "App size, battery and data"
minutes: 180
outcomes:
  - "Shrink the app's download and install size."
  - "Reduce battery and data use."
  - "Respect the constraints of cheap phones and plans."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Smaller download, lighter on battery and data

A 60 MB app over expensive mobile data, draining a small battery, loses us users before they start. Shrink the app, and cut its battery and data use. On our users' phones and plans, every megabyte and every percent of battery counts.

## Concept

**App size**: build a **release** with tree-shaking and split per ABI so each phone downloads only its code:

```bash
flutter build apk --release --split-per-abi      # smaller per-device APKs
flutter build appbundle --release                # Play Store serves optim/split
```

Check what is big: `--analyze-size`. Cut large assets, compress images, drop unused packages and fonts.

**Battery/data**: avoid continuous location/polling (you already read location once); batch network calls and sync opportunistically (e.g. only on reconnect, not constantly); cache so the app does not refetch the same data; compress uploads (proof photos). Use `connectivity_plus` to avoid retry storms when offline.

**Data awareness**: show download/upload sizes where it matters; let sync wait for Wi-Fi if the driver prefers. Being light is a competitive advantage in our market, not a nicety.

## Watch it done

Zainab builds `--split-per-abi` and `--analyze-size`: the per-device APK is a fraction of the universal one. She compresses proof photos before upload (big data saving), removes an unused charting package and an extra font, and confirms sync only runs on reconnect, not on a timer. Smaller download, lighter data, less battery.

## Lab

1. Build a release with `--split-per-abi` (and/or an app bundle). Run `--analyze-size`; record the size and the biggest contributors.
2. Make at least three reductions: compress images, remove unused packages/assets/fonts, ensure no continuous location/polling, compress uploads.
3. Rebuild; record the new size and note the battery/data wins. Commit a short `SIZE.md`.

## Your variation

Add a setting "Sync on Wi-Fi only" that holds the queue until Wi-Fi is available, so drivers on costly data control when uploads happen.

## Workplace note

In markets dominated by cheap phones and pay-as-you-go data, a small, light app reaches people a bloated one never will. A developer who ships split release builds, trims size, and respects battery and data builds products that actually get installed and kept.
