---
id: m3-access-project
lang: en
title: "Project: enforce correct access control across an app"
minutes: 150
outcomes:
  - "Audit and fix an app's access control."
  - "Apply consistent authorization."
  - "Verify no data leaks across users."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Lock down who can reach what

Audit and fix access control across a practice app: ensure every resource and action enforces correct, consistent, server-side authorization, so no user can reach data or actions that aren't theirs — then verify by testing as different users that the boundaries hold.

## Concept

This is a full access-control remediation. You **audit** every resource and action in the app for authorization (who should be allowed, is it checked server-side, deny-by-default, object-level), **fix** the gaps consistently (ideally centralising the checks so they can't be forgotten), and crucially **verify by testing as different users**: log in as user A and confirm you cannot reach user B's data or admin actions, across the app. This cross-user testing is how you prove access control actually holds — the most common place real apps leak. Centralising and consistently enforcing authorization is what makes an app's access control trustworthy.

## Watch it done

Hawa audits every endpoint, centralises the authorization checks so none can be skipped, and then tests as user A trying to reach user B's data and admin functions — all correctly denied. 'The audit finds the gaps, centralising prevents new ones, and cross-user testing proves it holds,' she says. 'That's how you make sure nobody reaches what isn't theirs.'

## Lab

1. Audit every resource/action in a practice app for correct, server-side, deny-by-default, object-level authorization.
2. Fix gaps consistently (centralise checks where possible).
3. Verify by testing as different users that boundaries hold (A can't reach B's data or admin actions).
4. Commit the remediation and the cross-user test results.

## Your variation

Add a note on how centralising authorization checks (vs scattering them) prevents future access-control bugs.

## Workplace note

A thorough, verified, consistently-enforced access-control remediation prevents the most common serious breaches (cross-user data exposure). Proving boundaries hold by cross-user testing is exactly how professional application security validates access control.
