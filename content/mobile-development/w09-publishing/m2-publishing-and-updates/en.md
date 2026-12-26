---
id: m2-publishing-and-updates
lang: en
title: "Publishing, updates and store readiness"
minutes: 180
outcomes:
  - "Prepare the store listing and policy requirements."
  - "Plan versioning and safe updates."
  - "Handle crashes and feedback after release."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Get it ready for the Play Store and for updates

A signed build is not a published app. Prepare everything a store needs — listing, privacy, permissions justification — and plan how we ship **updates** safely and learn about **crashes** in the field. You will prepare the materials and the plan; publishing to a live account is the owner's to do.

## Concept

**Store readiness** (Google Play):

- **Listing**: title, short and full description, screenshots, a feature graphic, category, contact details.
- **Privacy & data safety**: a privacy policy URL, and an honest **Data Safety** declaration — what data you collect (location, photos), why, whether it is shared, how it is protected. Match it to what the app actually does.
- **Permissions**: justify each permission (camera = proof of delivery, location = delivery confirmation); remove any you do not use. Stores reject unexplained permissions.
- **Target API level** and content rating as the store requires.

**Updates**: bump the version/build number each release; test the **upgrade path** (a user on the old version updating keeps their local data — run a DB migration if the schema changed). Roll out gradually (staged rollout) so a bad build hits few users.

**After release**: add crash reporting (Firebase Crashlytics or Sentry — free tiers) so you learn about crashes with stack traces; watch reviews and ANRs; fix and ship an update.

## Watch it done

Zainab writes the listing text and a Data Safety declaration that matches the app (collects location and photos for delivery proof, stored on device, synced to KFL). She justifies each permission, bumps the version, tests that updating from 1.0.0 keeps local deliveries (a migration handles a new column), and adds Crashlytics. A complete readiness pack and update plan — ready for the owner to publish.

## Lab

1. Prepare the store listing text (title, descriptions, screenshots list, category) and a privacy policy outline.
2. Write an honest Data Safety declaration and a per-permission justification matching the app.
3. Plan updates: version bump, a tested upgrade path (local data survives; a DB migration if needed), staged rollout. Add crash reporting (or describe it).
4. Put it all in `RELEASE-READINESS.md`. Commit.

## Your variation

Write the DB migration for one schema change (e.g. adding the proof-photo column) and test that a user upgrading from the previous version keeps their existing deliveries.

## Workplace note

The gap between "it builds" and "it is safely in users' hands and updatable" is full of exactly the things stores and regulators check: honest data declarations, justified permissions, safe upgrades, crash visibility. A developer who prepares all of it is ready to own an app in production — the real finish line.
