---
id: m3-testing-project
lang: en
title: "Project: a security testing regime for an app"
minutes: 150
outcomes:
  - "Build a complete security testing regime."
  - "Combine automated and manual testing."
  - "Document coverage and gaps."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Build a regime that keeps an app secure

Build a complete security testing regime for a practice app: automated testing in CI (SAST, DAST, dependency and secret scanning), a manual review checklist for what tools miss, and documentation of coverage and gaps — a regime that keeps the app secure as it changes, not just once.

## Concept

This integrates the week into an ongoing security testing regime — how an app stays secure over time. It combines **automated testing** (SAST, DAST, dependency/secret scanning in CI — continuous, gated) with **manual review** for what tools can't catch (business-logic flaws, access-control gaps, design issues — which no scanner finds), guided by a **checklist** (e.g. based on OWASP ASVS). You document the **coverage** (what's tested and how) and the **gaps** (what still relies on manual review or isn't covered), so the team knows the real state of the app's security assurance. A regime — not a one-off test — is what actually keeps software secure, which is the whole point of security testing.

## Watch it done

Hawa assembles the regime: CI runs SAST, DAST, dependency and secret scans on every change; a manual checklist covers access control and business logic each release; coverage and gaps documented. 'Tools catch the known patterns continuously; humans catch the logic and access-control flaws tools can't,' she says. 'Together, documented, that's a regime that keeps the app secure as it grows — not a one-time scan.'

## Lab

1. Build an automated security testing regime in CI (SAST, DAST, dependency and secret scanning).
2. Add a manual review checklist for what tools miss (logic, access control, design).
3. Document coverage and gaps (what's assured automatically, what relies on manual review).
4. Commit the regime and its documentation.

## Your variation

Name one class of vulnerability no automated tool will catch for your app, and how your manual checklist covers it.

## Workplace note

A complete security testing regime — automated plus manual, continuous, with documented coverage and gaps — is what actually keeps an app secure over its life. Building one shows you understand that security is an ongoing process, which is exactly how professionals treat it.
