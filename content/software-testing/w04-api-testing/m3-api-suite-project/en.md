---
id: m3-api-suite-project
lang: en
title: "Project: the API test suite"
minutes: 180
outcomes:
  - "Assemble a full API suite covering the contract."
  - "Run it in CI against a running service."
  - "Report API quality clearly."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** A full, CI-run API suite

Bring your API tests together into a **full suite** covering the parcels API's contract, errors, auth, authorization and stateful behaviour — running in CI against a freshly started service on every push, with a short report of what it covers. This is a major automation deliverable and a core piece of the capstone. Portfolio piece.

## Concept

A full API suite is **comprehensive, independent and automated**:

- **Comprehensive**: every endpoint's happy path, every error path, auth/authorization, and the key stateful flows — traced back to the API's contract/requirements.
- **Independent & repeatable**: fixtures set up and tear down data; the suite passes in any order; no reliance on manual state.
- **Automated in CI**: a workflow starts the API (and its database) — e.g. via Docker — waits for health, runs `pytest`, and fails the build on any failure. Secrets come from CI's encrypted store.
- **Reported**: a short summary of endpoints/paths covered and any known gaps.

This is the layer that catches most backend regressions cheaply, before the UI or a customer ever sees them.

## Watch it done

Patrick organises tests by endpoint, adds fixtures for a clean database and tokens, and writes a CI workflow that spins up the API + Postgres with Docker, waits for `/health`, and runs the suite. A regression (a PATCH that stops persisting) turns the build red before merge. His `API-TESTS.md` lists coverage and the one documented gap.

## Lab

1. Assemble the full suite: all endpoints' happy and error paths, auth, authorization, and key stateful flows, organised and independent.
2. Write a CI workflow that starts the service (and DB), waits for health, and runs `pytest`; fail the build on any failure. Keep secrets in CI.
3. Write `API-TESTS.md`: endpoints/paths covered, how to run it, known gaps. Commit.

## Your variation

Add a tiny "contract smoke test" that can run against a deployed environment (read-only, safe endpoints) as a post-deploy health check.

## Workplace note

A comprehensive, independent, CI-run API suite is one of the highest-value things a QA engineer builds: it guards the backend contract automatically and cheaply. "The API has a full test suite that runs on every push" is a statement that makes a team move faster with confidence.
