---
id: m3-test-plan-project
lang: en
title: "Project: a test plan for a release"
minutes: 180
outcomes:
  - "Scope what to test for a release by risk."
  - "Write a usable, lightweight test plan."
  - "Define entry/exit criteria and what you will not test."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Plan the testing for the next portal release

The portal is shipping a release (login, track, prices, pay). Plan the testing: what you will test, how, in what order of risk, what you will *not* test, and when testing is "done". Keep it short enough that people actually read it. This is your first real QA deliverable.

## Concept

A **test plan** says how a release will be tested — not a 40-page document, but a clear, short plan:

- **Scope**: the features in this release; **out of scope**: what you will not test (and why).
- **Risk-based priority**: rank features by risk (impact x likelihood). Money and login are high; a footer link is low. Spend effort there.
- **Approach**: what kinds of testing (manual exploratory, automated unit/API/UI — coming weeks), and at which level.
- **Test cases / charters**: the key scenarios to cover (link to your test cases next week).
- **Environment & data**: where you test (a test build, never production), what test accounts/data.
- **Entry criteria** (when testing can start: build deployed, test data ready) and **exit criteria** (when it is "done enough" to ship: all high-severity bugs fixed, critical journeys pass).
- **Risks & assumptions**.

Short, honest, risk-ranked, with clear done-criteria is what makes a plan usable.

## Watch it done

Patrick writes a two-page plan: scope (login, track, prices, pay), out of scope (admin tools), features ranked by risk (pay highest), approach per feature, test accounts and a staging URL, entry/exit criteria ("ship when no high-severity bugs open and the four critical journeys pass"), and the risks. The team reads it in five minutes and knows exactly what "tested" will mean.

## Lab

1. Write `test-plan.md` for the release: scope and out-of-scope, features ranked by risk, test approach per feature, environment and test data, entry and exit criteria, and risks/assumptions.
2. Keep it to about two pages — usable, not exhaustive.
3. List the top ten scenarios you will cover (you will turn these into test cases next week). Commit.

## Your variation

Add a one-paragraph "release recommendation" template you will fill after testing: ship / ship-with-known-issues / do-not-ship, with the evidence that decision rests on.

## Workplace note

A short, risk-based test plan with clear exit criteria is what lets a team decide, with evidence, whether to ship. Testers who can plan — not just execute — are trusted with releases and move quickly into lead roles.
