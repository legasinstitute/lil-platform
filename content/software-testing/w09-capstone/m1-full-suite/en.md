---
id: m1-full-suite
lang: en
title: "Capstone part 1: full test suite and automation"
minutes: 420
outcomes:
  - "Integrate all test levels into one quality effort."
  - "Automate the suite in CI as a quality gate."
  - "Prove the portal's quality with evidence."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Own the portal's quality — end to end

This is it. Take everything and own the KFL portal's quality: a test plan and cases, an automated suite across unit, API and UI levels, performance and basic security testing, exploratory sessions, all running in CI as a quality gate — with the real bugs found and reported. This is the centre of your QA portfolio.

## Concept

Judge the capstone against a **definition of done for quality**, not a count of tests:

- **Planned**: a test plan and requirement-traced cases for the portal's core features (weeks 1-2).
- **Automated across the pyramid**: trustworthy unit tests (logic), API tests (contract + auth/authorization), and a few robust E2E journeys — all green in CI, gating merges (weeks 3-5).
- **Non-functional**: a load test with a report and a front-end performance check against a budget; a safe security scan with verified findings (weeks 6-7).
- **Explored**: exploratory sessions on risky areas, with charters, notes and bug reports (week 2).
- **Real bugs found and reported**: clear, reproducible reports, severity/priority, traced.
- **Strategy & CI**: one test strategy and a CI pipeline running the suite on every push.

Plan first; cut scope to what you can do *well* in the week. Reuse everything you built across the course — this is the integration and completion of it into one owned quality effort for the portal.

## Watch it done

You do this one. Everything you need you built in the weekly projects; the capstone assembles it into one coherent, automated, CI-gating quality effort over the portal, and surfaces the real bugs.

## Lab

1. Plan: a test plan + requirement-traced cases for the core features; your definition of done for quality.
2. Build/assemble the automated suite across unit, API and UI; make it green and gate merges in CI.
3. Run non-functional (load + front-end perf against a budget; a safe security scan with verified findings) and exploratory sessions; report all real bugs.
4. Commit everything; ensure CI is green; keep a clear folder structure and a README of how to run each suite.

## Your variation

Add a short "quality dashboard" (even a markdown table) summarising suite status, coverage, open bugs by severity, and performance headlines — the at-a-glance view a team checks daily.

## Workplace note

Owning a product's quality end to end — planned, automated across the pyramid, running in CI, with non-functional testing and honest bug reports — is exactly what a QA engineer does. Being able to show it for a real app is the strongest proof that you can do the job.
