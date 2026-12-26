---
id: m3-ship-it-project
lang: en
title: "Project: the release pack"
minutes: 180
outcomes:
  - "Produce a complete, installable release and its materials."
  - "Document install, data and update story."
  - "Ship something a user could actually install."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Hand me a release pack

Produce the full **release pack**: a signed installable build, the store-readiness materials, the update plan, and a clear README with install instructions and the data/privacy story. Someone should be able to install your app from your artifact and understand exactly what it does with their data. Portfolio piece.

## Concept

A release pack is everything needed to put the app in someone's hands responsibly:

- **The build**: a signed release APK (direct install) and/or app bundle, with the version recorded.
- **Install instructions**: how to install the APK on an Android phone (and the caveats of installing outside the store).
- **The listing + Data Safety + permissions justification** (from the previous module).
- **Privacy**: a short, honest privacy note — what data, why, where it lives, how to delete it.
- **Update story**: how updates ship and that local data is preserved.
- **README** tying it together, with screenshots.

Assemble it cleanly; keep every secret (keystore) out of it. This is the difference between a project and a product you can hand over.

## Watch it done

Zainab builds the signed APK, writes install instructions, folds in the listing, Data Safety and permissions justification, and a plain privacy note. Her README shows screenshots, the version, how to install, and the data story. A colleague installs the APK on their own phone from her artifact and uses the app — understanding, from the README, exactly what it does with their data.

## Lab

1. Build the signed release (APK and/or app bundle); record the version. Keep the keystore out of the artifact.
2. Write install instructions and a short, honest privacy note (data collected, why, where, how to delete).
3. Assemble the release pack: build + listing + Data Safety + permissions + privacy + update story, tied together in a README with screenshots.
4. Have someone (or yourself on another device) install from your artifact and confirm the README matches reality. Commit.

## Your variation

Add an in-app "About & privacy" screen that shows the version and the same data/privacy summary, so the information travels with the app, not just the listing.

## Workplace note

A clean release pack — installable build, honest data story, update plan, clear README — is what turns weeks of building into something you can actually hand to a user or an employer. "Here is the app, install it, and here is exactly what it does with your data" is the most professional thing a mobile developer can say.
