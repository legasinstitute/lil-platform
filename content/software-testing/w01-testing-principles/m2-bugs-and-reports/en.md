---
id: m2-bugs-and-reports
lang: en
title: "Finding and reporting bugs"
minutes: 150
outcomes:
  - "Reproduce a bug reliably and isolate the cause."
  - "Write a bug report a developer can act on."
  - "Judge severity and priority."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Our bug reports are useless

"It's broken" is not a bug report. Developers waste hours because reports do not say what was done, what happened, and what should have happened. Explore the KFL portal, find real bugs, and write reports so good a developer can reproduce and fix each one without asking you a single question.

## Concept

A bug is a **difference between actual and expected behaviour**. A good report lets anyone reproduce it:

- **Title**: specific ("Fee shows 0 for parcels over 50kg", not "fee bug").
- **Steps to reproduce**: numbered, from a known starting state, every step.
- **Expected** result vs **Actual** result — the heart of the report.
- **Environment**: browser/device/version, URL, account/role.
- **Evidence**: a screenshot, the error message, a console/network log.
- **Severity** (how bad the impact: crash/data-loss = high, cosmetic = low) and **Priority** (how soon to fix, a business call). They differ: a typo on the homepage can be low severity but high priority.

**Reproduce first.** A bug you cannot reproduce reliably cannot be fixed with confidence — isolate the exact conditions (which input, which role, which step). Explore with purpose: try boundaries, empty values, the back button, double-clicks, slow network — where real bugs hide.

## Watch it done

Patrick explores the portal and finds that submitting the track form with trailing spaces returns "not found" for a valid parcel. He reproduces it three times, narrows it to the un-trimmed input, and writes: title, exact steps, expected ("parcel found"), actual ("No parcel"), environment, a screenshot, severity medium, priority high (customers hit it daily). A developer fixes it in minutes because nothing is ambiguous.

## Lab

1. Explore the KFL portal (or a provided build) with purpose: boundaries, empty/odd inputs, navigation, errors. Find at least five genuine issues.
2. Write each as a proper bug report (`bugs.md` or a report per bug): title, steps, expected, actual, environment, evidence, severity, priority.
3. Reproduce each at least twice before reporting; note if any is intermittent. Commit.

## Your variation

Take one bug and write the **minimal** reproduction — the fewest steps and simplest input that still triggers it. Minimal repros are what developers love most.

## Workplace note

A clear, reproducible bug report is the single most valuable everyday output of a tester. Developers trust and prioritise testers whose reports never bounce back with "cannot reproduce" — it is the craft that makes you useful from day one.
