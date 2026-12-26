---
id: m3-unit-suite-project
lang: en
title: "Project: a trustworthy unit suite"
minutes: 180
outcomes:
  - "Build a meaningful unit-test suite for a module."
  - "Make it fast, isolated and readable."
  - "Run it automatically and report results."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** A unit suite we trust for one module

Take one real module of the portal (the fee/pricing logic, or the sync/queue logic) and build a **unit-test suite we trust**: designed cases, edges, errors, fixtures, mocked boundaries, meaningful coverage — fast and green, running on every change. Report what it covers and what it deliberately does not. Portfolio piece.

## Concept

A trustworthy unit suite is: **behaviour-named** tests (so a failure is self-explaining), **arranged with fixtures**, **isolated** from external dependencies (mocked boundaries), **covering** the important logic and branches (not chasing 100%), **fast** (runs in seconds), and **run automatically** (locally with `pytest`, and in CI on every push). A short **README/report** states what the suite covers, the coverage figure, and the known gaps — honesty beats a fake 100%.

Build the smallest suite that genuinely earns trust for that module, rather than a huge one full of weak assertions. This is the unit-level foundation the API and UI suites (coming weeks) sit on.

## Watch it done

Patrick picks the sync/queue logic, writes behaviour-named parametrised tests for enqueue/flush/partial-failure/idempotency, fixtures for a fresh queue, and a fake API. Coverage is 92% with the uncovered lines being trivial logging. `pytest` runs in under a second; he adds it to CI. His short report lists covered behaviours, the coverage number, and the one gap (real-network behaviour, tested at integration level later).

## Lab

1. Choose one real module. Build a unit suite: designed cases + boundaries + error cases, behaviour-named, with fixtures and mocked boundaries.
2. Measure coverage; cover the important gaps; keep it fast and green.
3. Add it to CI (or describe the workflow) so it runs on every push.
4. Write a short `UNIT-TESTS.md`: what it covers, coverage figure, known gaps. Commit.

## Your variation

Introduce a deliberate bug in the module and confirm a specific test catches it with a clear message — then revert. Proof your suite actually guards the behaviour.

## Workplace note

A fast, isolated, meaningfully-covered unit suite that runs in CI is the bedrock of a healthy codebase — it catches most regressions cheaply, long before they reach a customer. Being able to build one for a real module, and report it honestly, is a core automation-engineer skill.
