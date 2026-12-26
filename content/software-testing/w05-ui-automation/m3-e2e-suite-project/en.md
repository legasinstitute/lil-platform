---
id: m3-e2e-suite-project
lang: en
title: "Project: the end-to-end suite"
minutes: 180
outcomes:
  - "Cover the critical journeys end to end."
  - "Run the UI suite in CI across browsers."
  - "Report end-to-end quality."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** The E2E safety net, in CI

Assemble your UI tests into an **end-to-end suite** covering the portal's critical journeys (register/login, track, prices, pay), structured with page objects, running in CI (headless, with traces on failure) on every change. Keep it small and critical — the few journeys that must never break. Portfolio piece and a key capstone input.

## Concept

A healthy E2E suite is **few, critical, robust and automated**:

- **Few and critical**: the journeys whose breakage is unacceptable (login, pay, track) — not every screen. E2E is the slow top of the test pyramid.
- **Robust**: page objects, user-facing locators, auto-waiting, clean test data — so it is not flaky.
- **Automated**: runs headless in CI on every push; traces/screenshots retained on failure; the build fails if a critical journey breaks.
- **Cross-browser** where it matters: run on Chromium at least, and Firefox/WebKit if the audience needs it.
- **Reported**: which journeys are covered, run time, and known gaps.

A small, green, trustworthy E2E suite that gates merges is worth more than a large flaky one that everyone ignores.

## Watch it done

Patrick finalises page objects for each journey, wires a CI job that starts the app, runs the suite headless with retain-on-failure tracing, and fails the build on any failure. He keeps it to five journeys that run in two minutes. `E2E-TESTS.md` lists the journeys, run time and the one gap (a payment edge tested at API level instead).

## Lab

1. Assemble the E2E suite covering the critical journeys (register/login, track, prices, pay), all behind page objects, independent, with clean data.
2. Wire CI to run it headless on every push with traces on failure; fail the build on failure. Keep it fast.
3. Write `E2E-TESTS.md`: journeys covered, run time, known gaps. Commit.

## Your variation

Add one accessibility check to a key page in the suite (e.g. with `axe-playwright` or Playwright's accessibility snapshot) and report any serious issue — ties quality to accessibility.

## Workplace note

A small, robust, CI-gating E2E suite over the critical journeys is the end-to-end safety net that lets a web team ship frequently without breaking login or payments. Being able to build and keep one trustworthy is exactly what "test automation engineer" means on a web product.
