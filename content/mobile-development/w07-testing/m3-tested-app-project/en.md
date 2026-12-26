---
id: m3-tested-app-project
lang: en
title: "Project: a tested release candidate"
minutes: 180
outcomes:
  - "Build a meaningful test suite across the pyramid."
  - "Gate changes on a green suite."
  - "Ship a tested, confidence-backed build."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Make this a release candidate we trust

Bring the app's tests up to the standard we ship on: solid unit coverage of logic and store, widget tests for key screens, and integration tests for the deliver and sync journeys — all green with one command, and ideally running automatically on every push. Produce a short test report. Portfolio piece.

## Concept

A release-candidate test suite is **layered and run automatically**:

- **Unit**: the rules, the store, the sync-queue logic (fast, many).
- **Widget**: the list, the deliver action, the forms' validation (medium).
- **Integration**: deliver end to end, and offline→sync (few, critical).

Run them all with `flutter test` and `flutter test integration_test`. For **CI**, a GitHub Actions workflow runs `flutter analyze` and `flutter test` on every push, gating merges (same idea as the Web Development course). A short **test report** states what is covered, what is not, and the known risks — honesty an employer values.

## Watch it done

Zainab fills gaps: store and sync-queue unit tests, widget tests for the deliver action and form validation, the two integration journeys. She adds a CI workflow running `flutter analyze` + `flutter test` on push. She writes `TEST-REPORT.md`: layers, what each covers, coverage gaps (e.g. real-device camera not automated), and the critical journeys that are guarded. Green, automated, documented.

## Lab

1. Reach a solid suite: unit (rules/store/queue), widget (list, deliver, form validation), integration (deliver, offline→sync). Make `flutter test` and `flutter test integration_test` green.
2. Add a CI workflow (`flutter analyze` + `flutter test` on push) — or describe it if you cannot run CI.
3. Write `TEST-REPORT.md`: coverage, gaps, guarded journeys. Commit.

## Your variation

Add `flutter analyze` to your pre-commit habit (or a git hook) so style/lint issues are caught before they reach CI.

## Workplace note

A layered, automated test suite with an honest report is what "release candidate" means on a real team. A developer who can show green unit/widget/integration tests on the critical paths, running in CI, is trusted to ship — and that is the bar this course is getting you to.
