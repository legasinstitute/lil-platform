---
id: m3-traceability-project
lang: en
title: "Project: cases traced to requirements"
minutes: 180
outcomes:
  - "Trace test cases to requirements so nothing is missed."
  - "Spot coverage gaps."
  - "Produce a clear, reviewable test-case set."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Prove we test every requirement

Managers ask "is this requirement tested?" and we cannot answer. Build a **traceability** matrix linking the release's requirements to your test cases, so every requirement is covered and any gap is visible. Deliver a reviewable test-case set for the release. Portfolio piece.

## Concept

**Traceability** links each **requirement** to the **test case(s)** that verify it. A simple matrix:

| Req ID | Requirement | Test case(s) | Covered? |
|---|---|---|---|
| R1 | Fee is correct for each city/weight/urgent | TC-fee-01..20 (decision table) | yes |
| R2 | Login locks after repeated failures | TC-login-07 | yes |
| R3 | Customer sees only their parcels | — | **GAP** |

It does two jobs: proves coverage ("every requirement has at least one test"), and exposes **gaps** (a requirement with no test) and **orphans** (a test that maps to no requirement — maybe testing the wrong thing). Each **test case** should be clear and runnable: id, title, preconditions, steps, test data, expected result, and the requirement it traces to.

Keep cases readable and maintainable: design-technique-derived (week 2), not a dump of every click. A reviewer should be able to read a case and run it.

## Watch it done

Patrick lists the release's requirements, writes test cases (reusing his decision-table and exploratory findings), and builds the matrix. Two gaps jump out: no case for "customer sees only their parcels" and none for the offline/slow path. He adds cases for both. Now he can tell the manager, with a table, exactly what is and is not covered.

## Lab

1. List the release's requirements (from the test plan / the app). Give each an id.
2. Write clear test cases (id, title, preconditions, steps, data, expected, traced requirement), reusing your week-2 designs and exploratory findings.
3. Build a traceability matrix; find and fill at least one coverage gap; flag any orphan tests.
4. Commit `test-cases.md` and `traceability.md`.

## Your variation

Mark each test case as a candidate for automation (unit / API / UI / manual-only) — this becomes your automation plan for the coming weeks.

## Workplace note

Traceability is how a QA team answers "are we covered?" with evidence rather than hope, and how auditors and managers gain confidence. A tester who can produce clear cases traced to requirements — and surface the gaps — is doing the core work of professional QA.
