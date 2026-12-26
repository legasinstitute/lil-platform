---
id: m1-test-strategy
lang: en
title: "Test strategy and the pyramid"
minutes: 180
outcomes:
  - "Design a layered test strategy for a product."
  - "Balance unit, API, UI and manual testing."
  - "Decide what to automate and what not to."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** One strategy for the whole portal

You now have tests at every level. Pull them into one **test strategy** for the portal: what we test at each level, what we automate vs test manually, where the risks are, and how it all runs in CI. This is how a QA lead thinks — and the thinking the capstone rests on.

## Concept

A **test strategy** says how a product is tested overall. The **test pyramid** guides the balance:

- **Many unit tests** (fast, cheap, pinpoint failures) — the base.
- **Some API/integration tests** (verify contracts and components together).
- **Few UI/E2E tests** (slow, fragile; reserve for critical journeys) — the top.
- **Exploratory/manual** testing alongside, for what automation cannot judge (usability, surprising bugs).

**Automate** the stable, repetitive, high-value checks (regression-prone logic, contracts, critical journeys); **do not automate** throwaway one-offs, things that change constantly, or judgment calls better done by a human. Map **risk to effort**: the highest-risk areas (money, auth) get the most testing at the most levels. Define **when tests run** (on push, nightly, pre-release) and the **quality gates** (what must be green to merge/ship). The anti-pattern is the "ice-cream cone" — lots of slow UI tests, few unit tests — which is slow and flaky.

## Watch it done

Patrick writes the portal's strategy: unit tests for fee/sync logic, API tests for the contract and authorization, five E2E journeys, exploratory sessions each release; automate all of those in CI, manual-only for usability; highest effort on pay and auth. Quality gate: all levels green + no high-severity bugs open to merge/ship. One page that says exactly how quality is assured.

## Lab

1. Write `TEST-STRATEGY.md` for the portal: what is tested at each level (unit/API/UI/exploratory), with examples from your own suites.
2. State what you automate vs test manually and why; map risk to testing effort; define when tests run and the quality gates for merge/ship.
3. Keep it to about two pages and consistent with the pyramid. Commit.

## Your variation

Audit your actual suites against your strategy: are you pyramid-shaped or ice-cream-cone? Note one rebalancing you would make.

## Workplace note

A clear, pyramid-shaped test strategy with explicit quality gates is what a QA lead owns — it makes quality predictable and fast rather than a last-minute scramble. Being able to write and defend one marks you as someone ready to lead testing, not just execute it.
